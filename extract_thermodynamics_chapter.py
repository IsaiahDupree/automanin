#!/usr/bin/env python3
"""
Extract a chapter from the thermodynamics textbook for processing
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from pipeline.pdf_processor import PDFProcessor

def setup_api_key():
    """Get OpenAI API key from environment"""
    
    # Try to get from leap/.env file
    env_file = Path(__file__).parent / "leap" / ".env"
    
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                if line.startswith("OPENAI_API_KEY="):
                    api_key = line.split("=", 1)[1].strip()
                    if api_key and api_key != "your_openai_api_key_here":
                        return api_key
    
    return None

def main():
    """Extract and analyze thermodynamics textbook chapter"""
    
    print("Thermodynamics Textbook Chapter Extractor")
    print("=" * 50)
    
    # Setup API key
    api_key = setup_api_key()
    if not api_key:
        print("Error: OpenAI API key not found!")
        print("Please set up your API key in leap/.env")
        return
    
    # Initialize processor
    processor = PDFProcessor(api_key)
    
    # PDF path
    pdf_path = r"C:\Users\Cypress\Documents\Classes\Aerothermodynamics\Books\Cengel Y. - Introduction to thermodynamics and heat transfer-McGraw Hill (2008).pdf"
    
    print(f"Processing PDF: {Path(pdf_path).name}")
    
    # Check if file exists
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file not found at {pdf_path}")
        print("Please verify the file path is correct.")
        return
    
    # List available chapters
    print("\nAnalyzing PDF structure...")
    chapters = processor.list_available_chapters(pdf_path)
    
    if not chapters:
        print("No chapters found in the PDF.")
        return
    
    print(f"\nFound {len(chapters)} chapters:")
    for i, chapter in enumerate(chapters):
        print(f"{i+1:2d}. Chapter {chapter['chapter_number']}: {chapter['title']}")
        print(f"     Pages {chapter['start_page']}-{chapter['end_page']}")
    
    # Let user select a chapter (for now, use first chapter)
    selected_chapter = chapters[0]  # You can modify this to allow user selection
    
    print(f"\nExtracting Chapter {selected_chapter['chapter_number']}...")
    print(f"Title: {selected_chapter['title']}")
    
    # Extract chapter content
    try:
        chapter_content = processor.extract_chapter_content(pdf_path, selected_chapter)
        
        print(f"\nChapter Extraction Complete!")
        print(f"Title: {chapter_content.title}")
        print(f"Content length: {len(chapter_content.content)} characters")
        print(f"Sections found: {len(chapter_content.sections)}")
        print(f"Key concepts: {len(chapter_content.key_concepts)}")
        print(f"Equations: {len(chapter_content.equations)}")
        print(f"Figures: {len(chapter_content.figures)}")
        
        # Show sections
        if chapter_content.sections:
            print(f"\nSections:")
            for section in chapter_content.sections[:5]:  # Show first 5 sections
                print(f"  {section['number']} {section['title']}")
        
        # Show key concepts
        if chapter_content.key_concepts:
            print(f"\nKey Concepts:")
            for concept in chapter_content.key_concepts[:10]:  # Show first 10 concepts
                print(f"  - {concept}")
        
        # Save chapter content for processing
        output_dir = Path(__file__).parent / "extracted_content"
        output_dir.mkdir(exist_ok=True)
        
        # Save as text file
        chapter_file = output_dir / f"chapter_{chapter_content.chapter_number}.txt"
        with open(chapter_file, 'w', encoding='utf-8') as f:
            f.write(f"Chapter {chapter_content.chapter_number}: {chapter_content.title}\n")
            f.write("=" * 80 + "\n\n")
            f.write(chapter_content.content)
        
        print(f"\nChapter saved to: {chapter_file}")
        
        # Save structured data
        import json
        
        chapter_data = {
            'title': chapter_content.title,
            'chapter_number': chapter_content.chapter_number,
            'page_range': chapter_content.page_range,
            'sections': chapter_content.sections,
            'key_concepts': chapter_content.key_concepts,
            'equations': chapter_content.equations,
            'content_length': len(chapter_content.content)
        }
        
        data_file = output_dir / f"chapter_{chapter_content.chapter_number}_data.json"
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(chapter_data, f, indent=2, ensure_ascii=False)
        
        print(f"Chapter data saved to: {data_file}")
        
        print(f"\nReady for Video Automation Pipeline!")
        print("This chapter can now be processed to create multiple educational animations.")
        
        return chapter_content
        
    except Exception as e:
        print(f"Error extracting chapter: {e}")
        return None

if __name__ == "__main__":
    main()
