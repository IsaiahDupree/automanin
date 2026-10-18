#!/usr/bin/env python3
"""
Enhanced PDF Processor using pymupdf4llm for better text extraction and LLM processing
Memory-efficient streaming for large textbooks
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple, Iterator
from dataclasses import dataclass
import re

# Enhanced PDF processing
import fitz  # PyMuPDF
import pymupdf4llm as p4l

# AI processing
from openai import OpenAI

@dataclass
class ChapterSegment:
    """Represents a segment of chapter content optimized for video generation"""
    title: str
    content: str
    markdown_content: str
    page_range: Tuple[int, int]
    content_type: str  # "concept", "formula", "example", "summary"
    key_concepts: List[str]
    equations: List[str]
    difficulty_level: str
    estimated_video_duration: int

class EnhancedPDFProcessor:
    """Memory-efficient PDF processor using pymupdf4llm for better LLM integration"""
    
    def __init__(self, openai_api_key: str):
        self.client = OpenAI(api_key=openai_api_key)
    
    def stream_pdf_pages(self, pdf_path: str, start_page: int = 0, end_page: Optional[int] = None) -> Iterator[Dict[str, Any]]:
        """Stream PDF pages without loading entire document into memory"""
        
        with fitz.open(pdf_path) as doc:
            total_pages = len(doc)
            end_page = end_page or total_pages
            
            for page_num in range(start_page, min(end_page, total_pages)):
                page = doc.load_page(page_num)
                
                # Extract text and markdown
                text = page.get_text("text")
                blocks = page.get_text("blocks")
                
                yield {
                    'page_number': page_num + 1,
                    'text': text,
                    'blocks': blocks,
                    'word_count': len(text.split()),
                    'has_images': len(page.get_images()) > 0
                }
    
    def extract_chapter_as_markdown(self, pdf_path: str, start_page: int, end_page: int) -> str:
        """Extract chapter content as clean Markdown using pymupdf4llm"""
        
        print(f"Extracting pages {start_page}-{end_page} as Markdown...")
        
        # Use pymupdf4llm for clean Markdown conversion
        try:
            # Extract specific page range
            with fitz.open(pdf_path) as doc:
                # Create temporary PDF with just the chapter pages
                chapter_doc = fitz.open()
                for page_num in range(start_page - 1, min(end_page, len(doc))):
                    chapter_doc.insert_pdf(doc, from_page=page_num, to_page=page_num)
                
                # Save temporary chapter PDF
                temp_path = "temp_chapter.pdf"
                chapter_doc.save(temp_path)
                chapter_doc.close()
            
            # Convert to Markdown
            markdown_content = p4l.to_markdown(temp_path)
            
            # Clean up
            os.unlink(temp_path)
            
            return markdown_content
            
        except Exception as e:
            print(f"Error extracting Markdown: {e}")
            # Fallback to regular text extraction
            return self._fallback_text_extraction(pdf_path, start_page, end_page)
    
    def _fallback_text_extraction(self, pdf_path: str, start_page: int, end_page: int) -> str:
        """Fallback text extraction if Markdown conversion fails"""
        
        content = ""
        for page_data in self.stream_pdf_pages(pdf_path, start_page - 1, end_page):
            content += page_data['text'] + "\n"
        
        return content
    
    def identify_thermodynamics_chapters(self, pdf_path: str) -> List[Dict[str, Any]]:
        """Identify thermodynamics chapters with better pattern matching"""
        
        print("Scanning for thermodynamics chapter boundaries...")
        
        # Known thermodynamics textbook structure
        typical_chapters = [
            {"number": 1, "title": "Introduction and Basic Concepts", "start_page": 26, "end_page": 61},
            {"number": 2, "title": "Energy, Energy Transfer, and General Energy Analysis", "start_page": 62, "end_page": 113},
            {"number": 3, "title": "Properties of Pure Substances", "start_page": 114, "end_page": 161},
            {"number": 4, "title": "Energy Analysis of Closed Systems", "start_page": 162, "end_page": 203},
            {"number": 5, "title": "Mass and Energy Analysis of Control Volumes", "start_page": 204, "end_page": 255},
            {"number": 6, "title": "The Second Law of Thermodynamics", "start_page": 256, "end_page": 299},
            {"number": 7, "title": "Entropy", "start_page": 300, "end_page": 374},
            {"number": 8, "title": "Mechanisms of Heat Transfer", "start_page": 376, "end_page": 420},
            {"number": 9, "title": "Steady Heat Conduction", "start_page": 421, "end_page": 480},
            {"number": 10, "title": "Transient Heat Conduction", "start_page": 481, "end_page": 540},
            {"number": 11, "title": "External Forced Convection", "start_page": 541, "end_page": 600},
            {"number": 12, "title": "Internal Forced Convection", "start_page": 601, "end_page": 660},
            {"number": 13, "title": "Natural Convection", "start_page": 661, "end_page": 720},
            {"number": 14, "title": "Radiation Heat Transfer", "start_page": 721, "end_page": 780}
        ]
        
        # Verify chapters exist by sampling pages
        verified_chapters = []
        
        for chapter in typical_chapters:
            try:
                # Sample a few pages to verify content
                sample_pages = list(self.stream_pdf_pages(
                    pdf_path, 
                    chapter['start_page'] - 1, 
                    chapter['start_page'] + 2
                ))
                
                if sample_pages and any(page['word_count'] > 50 for page in sample_pages):
                    verified_chapters.append(chapter)
                    print(f"  [OK] Chapter {chapter['number']}: {chapter['title']}")
                
            except Exception as e:
                print(f"  [ERROR] Could not verify Chapter {chapter['number']}: {e}")
                continue
        
        return verified_chapters
    
    def extract_chapter_segments(self, pdf_path: str, chapter_info: Dict[str, Any]) -> List[ChapterSegment]:
        """Extract chapter and break into video-ready segments"""
        
        print(f"Processing Chapter {chapter_info['number']}: {chapter_info['title']}")
        
        # Extract as Markdown for better LLM processing
        markdown_content = self.extract_chapter_as_markdown(
            pdf_path, 
            chapter_info['start_page'], 
            chapter_info['end_page']
        )
        
        print(f"Extracted {len(markdown_content)} characters of Markdown content")
        
        # Break into segments using AI
        segments = self._create_video_segments(
            chapter_info['title'],
            markdown_content,
            chapter_info['number']
        )
        
        return segments
    
    def _create_video_segments(self, chapter_title: str, markdown_content: str, chapter_num: int) -> List[ChapterSegment]:
        """Use AI to create video-ready segments from Markdown content"""
        
        # Process in chunks to avoid token limits
        chunk_size = 12000
        chunks = [markdown_content[i:i+chunk_size] for i in range(0, len(markdown_content), chunk_size)]
        
        all_segments = []
        
        for i, chunk in enumerate(chunks[:3]):  # Process first 3 chunks
            print(f"  Processing chunk {i+1}/{min(3, len(chunks))}...")
            
            prompt = f"""
            Analyze this thermodynamics textbook content and create educational video segments.
            
            Chapter: {chapter_title}
            Content (Markdown format): {chunk}
            
            Create 4-6 video segments from this content. Each segment should be 30-90 seconds and teach one clear concept.
            
            For each segment, provide:
            {{
                "title": "Clear, engaging title",
                "content": "Main educational content (2-3 sentences)",
                "content_type": "concept|formula|example|summary",
                "key_concepts": ["concept1", "concept2", "concept3"],
                "equations": ["equation1", "equation2"] (if any),
                "difficulty_level": "beginner|intermediate|advanced",
                "estimated_video_duration": 30-90 (seconds)
            }}
            
            Focus on:
            - Thermodynamics fundamentals
            - Phase diagrams and property relationships
            - Energy analysis and conservation
            - Heat transfer mechanisms
            - Practical applications
            
            Return as JSON array of segments.
            """
            
            try:
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=2500
                )
                
                segments_text = response.choices[0].message.content
                
                # Parse JSON response
                try:
                    segments_data = json.loads(segments_text)
                    
                    for seg_data in segments_data:
                        segment = ChapterSegment(
                            title=seg_data.get('title', f'Segment {len(all_segments) + 1}'),
                            content=seg_data.get('content', ''),
                            markdown_content=chunk[:1000],  # Store relevant chunk
                            page_range=(0, 0),  # Will be set later if needed
                            content_type=seg_data.get('content_type', 'concept'),
                            key_concepts=seg_data.get('key_concepts', []),
                            equations=seg_data.get('equations', []),
                            difficulty_level=seg_data.get('difficulty_level', 'intermediate'),
                            estimated_video_duration=seg_data.get('estimated_video_duration', 60)
                        )
                        all_segments.append(segment)
                        
                except json.JSONDecodeError as e:
                    print(f"    Failed to parse JSON for chunk {i+1}: {e}")
                    continue
                    
            except Exception as e:
                print(f"    Error processing chunk {i+1}: {e}")
                continue
        
        print(f"  Created {len(all_segments)} video segments")
        return all_segments
    
    def save_processed_chapter(self, chapter_info: Dict[str, Any], segments: List[ChapterSegment], output_dir: Path):
        """Save processed chapter data for video generation"""
        
        output_dir.mkdir(exist_ok=True)
        
        # Save chapter summary
        chapter_data = {
            "chapter_info": chapter_info,
            "total_segments": len(segments),
            "segments": [
                {
                    "title": seg.title,
                    "content": seg.content,
                    "content_type": seg.content_type,
                    "key_concepts": seg.key_concepts,
                    "equations": seg.equations,
                    "difficulty_level": seg.difficulty_level,
                    "estimated_video_duration": seg.estimated_video_duration
                }
                for seg in segments
            ]
        }
        
        summary_file = output_dir / f"chapter_{chapter_info['number']}_enhanced.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(chapter_data, f, indent=2, ensure_ascii=False)
        
        # Save individual segment files for video generation
        segments_dir = output_dir / f"chapter_{chapter_info['number']}_segments"
        segments_dir.mkdir(exist_ok=True)
        
        for i, segment in enumerate(segments):
            segment_file = segments_dir / f"segment_{i+1:02d}.json"
            segment_data = {
                "title": segment.title,
                "content": segment.content,
                "markdown_content": segment.markdown_content,
                "content_type": segment.content_type,
                "key_concepts": segment.key_concepts,
                "equations": segment.equations,
                "difficulty_level": segment.difficulty_level,
                "estimated_video_duration": segment.estimated_video_duration
            }
            
            with open(segment_file, 'w', encoding='utf-8') as f:
                json.dump(segment_data, f, indent=2, ensure_ascii=False)
        
        print(f"Saved chapter data to: {summary_file}")
        print(f"Saved {len(segments)} segment files to: {segments_dir}")
        
        return summary_file, segments_dir

def main():
    """Demo the enhanced PDF processor"""
    
    # Setup API key
    env_file = Path(__file__).parent.parent.parent / "leap" / ".env"
    api_key = None
    
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                if line.startswith("OPENAI_API_KEY="):
                    api_key = line.split("=", 1)[1].strip()
                    break
    
    if not api_key:
        print("Error: OpenAI API key not found!")
        return
    
    # Initialize processor
    processor = EnhancedPDFProcessor(api_key)
    
    # PDF path
    pdf_path = r"C:\Users\Cypress\Documents\Classes\Aerothermodynamics\Books\Cengel Y. - Introduction to thermodynamics and heat transfer-McGraw Hill (2008).pdf"
    
    if not os.path.exists(pdf_path):
        print(f"Error: PDF not found at {pdf_path}")
        return
    
    print("Enhanced PDF Processor Demo")
    print("=" * 40)
    
    # Identify chapters
    chapters = processor.identify_thermodynamics_chapters(pdf_path)
    
    if not chapters:
        print("No chapters found!")
        return
    
    print(f"\nFound {len(chapters)} chapters")
    
    # Process Chapter 3 (Properties of Pure Substances) as example
    target_chapter = next((ch for ch in chapters if ch['number'] == 3), None)
    
    if not target_chapter:
        print("Chapter 3 not found!")
        return
    
    # Extract and segment chapter
    segments = processor.extract_chapter_segments(pdf_path, target_chapter)
    
    if segments:
        # Save processed data
        output_dir = Path(__file__).parent.parent.parent / "extracted_content"
        summary_file, segments_dir = processor.save_processed_chapter(
            target_chapter, segments, output_dir
        )
        
        print(f"\nProcessing Complete!")
        print(f"Chapter: {target_chapter['title']}")
        print(f"Segments created: {len(segments)}")
        print(f"Ready for video automation pipeline!")

if __name__ == "__main__":
    main()
