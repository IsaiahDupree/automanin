#!/usr/bin/env python3
"""
Extract a specific chapter from the thermodynamics textbook
"""

import os
import sys
import json
from pathlib import Path
import fitz  # PyMuPDF
from openai import OpenAI

def setup_api_key():
    """Get OpenAI API key from environment"""
    env_file = Path(__file__).parent / "leap" / ".env"
    
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                if line.startswith("OPENAI_API_KEY="):
                    api_key = line.split("=", 1)[1].strip()
                    if api_key and api_key != "your_openai_api_key_here":
                        return api_key
    return None

def find_chapter_boundaries(pdf_path: str):
    """Find actual chapter boundaries in the thermodynamics textbook"""
    
    print("Scanning for chapter boundaries...")
    doc = fitz.open(pdf_path)
    
    chapters = []
    
    # Look for chapter patterns in first 100 pages (table of contents area)
    for page_num in range(min(100, len(doc))):
        page = doc.load_page(page_num)
        text = page.get_text()
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Look for chapter patterns like "Chapter 2" or "2 Properties of Pure Substances"
            if any(keyword in line.lower() for keyword in ['chapter', 'properties of pure', 'energy analysis', 'second law', 'entropy', 'heat transfer']):
                if len(line) < 100 and any(char.isdigit() for char in line):
                    print(f"Found potential chapter: {line}")
    
    # Manual chapter definitions based on typical thermodynamics textbook structure
    typical_chapters = [
        {"number": 1, "title": "Introduction and Basic Concepts", "start_page": 26, "end_page": 61},
        {"number": 2, "title": "Energy, Energy Transfer, and General Energy Analysis", "start_page": 62, "end_page": 113},
        {"number": 3, "title": "Properties of Pure Substances", "start_page": 114, "end_page": 161},
        {"number": 4, "title": "Energy Analysis of Closed Systems", "start_page": 162, "end_page": 203},
        {"number": 5, "title": "Mass and Energy Analysis of Control Volumes", "start_page": 204, "end_page": 255},
        {"number": 6, "title": "The Second Law of Thermodynamics", "start_page": 256, "end_page": 299},
        {"number": 7, "title": "Entropy", "start_page": 300, "end_page": 374},
        {"number": 8, "title": "Mechanisms of Heat Transfer", "start_page": 376, "end_page": 420},
        {"number": 9, "title": "Steady Heat Conduction", "start_page": 421, "end_page": 480}
    ]
    
    doc.close()
    return typical_chapters

def extract_chapter(pdf_path: str, chapter_info: dict, api_key: str):
    """Extract a specific chapter with proper content processing"""
    
    print(f"\nExtracting Chapter {chapter_info['number']}: {chapter_info['title']}")
    print(f"Pages {chapter_info['start_page']}-{chapter_info['end_page']}")
    
    doc = fitz.open(pdf_path)
    chapter_text = ""
    
    # Extract text from specified page range
    for page_num in range(chapter_info['start_page'] - 1, min(chapter_info['end_page'], len(doc))):
        page = doc.load_page(page_num)
        page_text = page.get_text()
        chapter_text += page_text + "\n"
    
    doc.close()
    
    # Clean up the text
    chapter_text = chapter_text.replace('\n\n\n', '\n\n')
    
    print(f"Extracted {len(chapter_text)} characters")
    
    # Use AI to extract key concepts and structure
    client = OpenAI(api_key=api_key)
    
    # Truncate for AI processing
    text_for_ai = chapter_text[:12000] if len(chapter_text) > 12000 else chapter_text
    
    prompt = f"""
    Analyze this thermodynamics textbook chapter and extract:
    1. Key concepts (10-15 main ideas)
    2. Important equations or formulas
    3. Main sections/topics covered
    4. Learning objectives
    
    Chapter: {chapter_info['title']}
    Content: {text_for_ai}
    
    Format as JSON with keys: key_concepts, equations, sections, learning_objectives
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500
        )
        
        ai_analysis = response.choices[0].message.content
        
        # Try to parse as JSON, fallback to text if needed
        try:
            analysis_data = json.loads(ai_analysis)
        except:
            analysis_data = {"raw_analysis": ai_analysis}
        
    except Exception as e:
        print(f"AI analysis failed: {e}")
        analysis_data = {}
    
    # Create chapter data structure
    chapter_data = {
        "chapter_number": chapter_info['number'],
        "title": chapter_info['title'],
        "page_range": [chapter_info['start_page'], chapter_info['end_page']],
        "content": chapter_text,
        "content_length": len(chapter_text),
        "ai_analysis": analysis_data
    }
    
    return chapter_data

def main():
    """Main extraction function"""
    
    print("Thermodynamics Chapter Extractor")
    print("=" * 40)
    
    # Setup
    api_key = setup_api_key()
    if not api_key:
        print("Error: OpenAI API key not found!")
        return
    
    pdf_path = r"C:\Users\Cypress\Documents\Classes\Aerothermodynamics\Books\Cengel Y. - Introduction to thermodynamics and heat transfer-McGraw Hill (2008).pdf"
    
    if not os.path.exists(pdf_path):
        print(f"Error: PDF not found at {pdf_path}")
        return
    
    # Find chapters
    chapters = find_chapter_boundaries(pdf_path)
    
    print(f"\nAvailable chapters:")
    for i, chapter in enumerate(chapters):
        print(f"{i+1:2d}. Chapter {chapter['number']}: {chapter['title']}")
        print(f"     Pages {chapter['start_page']}-{chapter['end_page']}")
    
    # For demo, let's extract Chapter 3: Properties of Pure Substances
    # This is a fundamental thermodynamics chapter perfect for educational videos
    selected_chapter = chapters[2]  # Chapter 3
    
    print(f"\nSelected: Chapter {selected_chapter['number']}")
    
    # Extract chapter
    chapter_data = extract_chapter(pdf_path, selected_chapter, api_key)
    
    # Save extracted chapter
    output_dir = Path(__file__).parent / "extracted_content"
    output_dir.mkdir(exist_ok=True)
    
    # Save full chapter data
    chapter_file = output_dir / f"chapter_{chapter_data['chapter_number']}_properties.json"
    with open(chapter_file, 'w', encoding='utf-8') as f:
        json.dump(chapter_data, f, indent=2, ensure_ascii=False)
    
    # Save just the text content
    text_file = output_dir / f"chapter_{chapter_data['chapter_number']}_properties.txt"
    with open(text_file, 'w', encoding='utf-8') as f:
        f.write(f"Chapter {chapter_data['chapter_number']}: {chapter_data['title']}\n")
        f.write("=" * 80 + "\n\n")
        f.write(chapter_data['content'])
    
    print(f"\nChapter extracted successfully!")
    print(f"Title: {chapter_data['title']}")
    print(f"Content length: {chapter_data['content_length']} characters")
    print(f"Saved to: {chapter_file}")
    print(f"Text saved to: {text_file}")
    
    # Show AI analysis if available
    if 'ai_analysis' in chapter_data and chapter_data['ai_analysis']:
        analysis = chapter_data['ai_analysis']
        
        if 'key_concepts' in analysis:
            print(f"\nKey Concepts Found:")
            for concept in analysis['key_concepts'][:8]:
                print(f"  - {concept}")
        
        if 'sections' in analysis:
            print(f"\nMain Sections:")
            for section in analysis['sections'][:5]:
                print(f"  - {section}")
    
    print(f"\nReady for Video Automation!")
    print("This chapter can now be processed into bite-sized educational animations.")
    
    return chapter_data

if __name__ == "__main__":
    main()
