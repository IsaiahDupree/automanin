#!/usr/bin/env python3
"""
PDF Content Processor
Extracts and processes chapters from educational PDFs for video automation
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

# PDF processing
import PyPDF2
import fitz  # PyMuPDF
from PIL import Image
import io

# AI processing
from openai import OpenAI

@dataclass
class ChapterContent:
    """Represents extracted chapter content"""
    title: str
    chapter_number: int
    content: str
    sections: List[Dict[str, str]]
    figures: List[Dict[str, Any]]
    equations: List[str]
    key_concepts: List[str]
    page_range: Tuple[int, int]

class PDFProcessor:
    """Processes educational PDFs and extracts chapter content"""
    
    def __init__(self, openai_api_key: str):
        self.client = OpenAI(api_key=openai_api_key)
    
    def extract_pdf_text(self, pdf_path: str) -> List[Dict[str, Any]]:
        """Extract text from PDF with page information"""
        
        pages = []
        
        try:
            # Use PyMuPDF for better text extraction
            doc = fitz.open(pdf_path)
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                pages.append({
                    'page_number': page_num + 1,
                    'text': text,
                    'word_count': len(text.split())
                })
            
            doc.close()
            return pages
            
        except Exception as e:
            print(f"Error extracting PDF text: {e}")
            return []
    
    def identify_chapters(self, pages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Identify chapter boundaries in the PDF"""
        
        chapters = []
        current_chapter = None
        
        # Common chapter patterns
        chapter_patterns = [
            r'CHAPTER\s+(\d+)',
            r'Chapter\s+(\d+)',
            r'^(\d+)\.\s+[A-Z]',
            r'^(\d+)\s+[A-Z][A-Z\s]+$'
        ]
        
        for page in pages:
            text = page['text']
            lines = text.split('\n')
            
            for line in lines[:10]:  # Check first 10 lines of each page
                line = line.strip()
                
                for pattern in chapter_patterns:
                    match = re.search(pattern, line, re.IGNORECASE)
                    if match:
                        # Found a new chapter
                        if current_chapter:
                            current_chapter['end_page'] = page['page_number'] - 1
                            chapters.append(current_chapter)
                        
                        chapter_num = int(match.group(1))
                        current_chapter = {
                            'chapter_number': chapter_num,
                            'title': line,
                            'start_page': page['page_number'],
                            'end_page': None
                        }
                        break
                
                if current_chapter and current_chapter['end_page'] is None:
                    break
        
        # Close the last chapter
        if current_chapter:
            current_chapter['end_page'] = pages[-1]['page_number']
            chapters.append(current_chapter)
        
        return chapters
    
    def extract_chapter_content(self, pdf_path: str, chapter_info: Dict[str, Any]) -> ChapterContent:
        """Extract detailed content from a specific chapter"""
        
        print(f"Extracting Chapter {chapter_info['chapter_number']}: {chapter_info['title']}")
        
        # Extract text from chapter pages
        doc = fitz.open(pdf_path)
        chapter_text = ""
        figures = []
        
        for page_num in range(chapter_info['start_page'] - 1, chapter_info['end_page']):
            page = doc.load_page(page_num)
            chapter_text += page.get_text() + "\n"
            
            # Extract figures/images
            image_list = page.get_images()
            for img_index, img in enumerate(image_list):
                try:
                    xref = img[0]
                    pix = fitz.Pixmap(doc, xref)
                    if pix.n - pix.alpha < 4:  # GRAY or RGB
                        img_data = pix.tobytes("png")
                        figures.append({
                            'page': page_num + 1,
                            'index': img_index,
                            'data': img_data,
                            'width': pix.width,
                            'height': pix.height
                        })
                    pix = None
                except:
                    continue
        
        doc.close()
        
        # Process content with AI
        sections = self._extract_sections(chapter_text)
        equations = self._extract_equations(chapter_text)
        key_concepts = self._extract_key_concepts(chapter_text)
        
        return ChapterContent(
            title=chapter_info['title'],
            chapter_number=chapter_info['chapter_number'],
            content=chapter_text,
            sections=sections,
            figures=figures,
            equations=equations,
            key_concepts=key_concepts,
            page_range=(chapter_info['start_page'], chapter_info['end_page'])
        )
    
    def _extract_sections(self, text: str) -> List[Dict[str, str]]:
        """Extract sections from chapter text"""
        
        sections = []
        
        # Look for section headers (numbers followed by titles)
        section_pattern = r'^(\d+\.?\d*)\s+([A-Z][A-Za-z\s]+)$'
        lines = text.split('\n')
        
        current_section = None
        current_content = []
        
        for line in lines:
            line = line.strip()
            
            match = re.match(section_pattern, line)
            if match and len(line) < 100:  # Likely a section header
                # Save previous section
                if current_section:
                    current_section['content'] = '\n'.join(current_content)
                    sections.append(current_section)
                
                # Start new section
                current_section = {
                    'number': match.group(1),
                    'title': match.group(2).strip(),
                    'content': ''
                }
                current_content = []
            else:
                if current_section:
                    current_content.append(line)
        
        # Save last section
        if current_section:
            current_section['content'] = '\n'.join(current_content)
            sections.append(current_section)
        
        return sections
    
    def _extract_equations(self, text: str) -> List[str]:
        """Extract mathematical equations from text"""
        
        equations = []
        
        # Look for equation patterns
        equation_patterns = [
            r'([A-Za-z]\s*=\s*[^=\n]+)',  # Simple equations
            r'(\([^)]+\))',  # Equations in parentheses
            r'(∆[A-Za-z]\s*=\s*[^=\n]+)',  # Delta equations
        ]
        
        for pattern in equation_patterns:
            matches = re.findall(pattern, text)
            equations.extend(matches)
        
        # Remove duplicates and filter
        equations = list(set(equations))
        equations = [eq.strip() for eq in equations if len(eq.strip()) > 5]
        
        return equations[:20]  # Limit to 20 equations
    
    def _extract_key_concepts(self, text: str) -> List[str]:
        """Extract key concepts using AI"""
        
        # Truncate text if too long
        if len(text) > 8000:
            text = text[:8000] + "..."
        
        prompt = f"""
        Analyze this thermodynamics textbook chapter and extract the key concepts.
        Focus on fundamental principles, laws, processes, and important terminology.
        
        Chapter content: {text}
        
        Return a list of 10-15 key concepts that students should understand from this chapter.
        Format as a simple list, one concept per line.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=800
            )
            
            concepts_text = response.choices[0].message.content
            concepts = [line.strip().lstrip('- ').lstrip('• ') 
                       for line in concepts_text.split('\n') 
                       if line.strip()]
            
            return concepts[:15]
            
        except Exception as e:
            print(f"Error extracting key concepts: {e}")
            return []
    
    def list_available_chapters(self, pdf_path: str) -> List[Dict[str, Any]]:
        """List all available chapters in the PDF"""
        
        print(f"Analyzing PDF: {pdf_path}")
        
        if not os.path.exists(pdf_path):
            print(f"Error: PDF file not found at {pdf_path}")
            return []
        
        # Extract text from PDF
        pages = self.extract_pdf_text(pdf_path)
        if not pages:
            return []
        
        print(f"Extracted text from {len(pages)} pages")
        
        # Identify chapters
        chapters = self.identify_chapters(pages)
        
        print(f"Found {len(chapters)} chapters:")
        for chapter in chapters:
            print(f"  Chapter {chapter['chapter_number']}: {chapter['title']}")
            print(f"    Pages {chapter['start_page']}-{chapter['end_page']}")
        
        return chapters

def create_chapter_processor(api_key: str) -> PDFProcessor:
    """Create a PDF processor instance"""
    return PDFProcessor(api_key)

if __name__ == "__main__":
    # Example usage
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Please set OPENAI_API_KEY environment variable")
        exit(1)
    
    processor = PDFProcessor(api_key)
    
    # Example PDF path
    pdf_path = r"C:\Users\Cypress\Documents\Classes\Aerothermodynamics\Books\Cengel Y. - Introduction to thermodynamics and heat transfer-McGraw Hill (2008).pdf"
    
    # List available chapters
    chapters = processor.list_available_chapters(pdf_path)
    
    if chapters:
        # Extract first chapter as example
        first_chapter = chapters[0]
        chapter_content = processor.extract_chapter_content(pdf_path, first_chapter)
        
        print(f"\nExtracted Chapter Content:")
        print(f"Title: {chapter_content.title}")
        print(f"Sections: {len(chapter_content.sections)}")
        print(f"Key Concepts: {len(chapter_content.key_concepts)}")
        print(f"Equations: {len(chapter_content.equations)}")
        print(f"Figures: {len(chapter_content.figures)}")
