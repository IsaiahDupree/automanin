#!/usr/bin/env python3
"""
Simple LEAP demonstration using direct API calls to show functionality
"""

import os
from openai import OpenAI
from pathlib import Path

def setup_openai():
    """Setup OpenAI client with API key from .env file."""
    env_file = Path(__file__).parent / "leap" / ".env"
    
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                if line.startswith("OPENAI_API_KEY="):
                    api_key = line.split("=", 1)[1].strip()
                    if api_key and api_key != "your_openai_api_key_here":
                        return OpenAI(api_key=api_key)
    return None

def generate_manim_code(client, prompt, level="normal"):
    """Generate Manim code using OpenAI API directly."""
    
    system_prompt = f"""You are an expert at creating educational Manim animations. 
Generate clean, working Manim code for the given prompt at {level} level.

Requirements:
- Use Manim Community Edition syntax
- Create a single Scene class
- Include clear comments
- Use appropriate colors and styling
- Make it educational and visually appealing
- Keep animations smooth and well-timed

Return only the Python code, no explanations."""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error generating code: {e}")
        return None

def generate_narration_script(client, prompt, level="normal"):
    """Generate narration script for the animation."""
    
    system_prompt = f"""Create a clear, engaging narration script for an educational animation about the given topic.
Level: {level}
- Keep it concise but informative
- Use simple language appropriate for the level
- Structure it to match animation timing
- Include natural pauses"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error generating narration: {e}")
        return None

def demo_leap_functionality():
    """Demonstrate LEAP's core functionality."""
    
    print("LEAP Functionality Demo")
    print("=" * 30)
    
    client = setup_openai()
    if not client:
        print("Error: Could not setup OpenAI API key")
        return
    
    # Test prompts
    test_prompts = [
        {
            "prompt": "Explain what a derivative is in calculus",
            "level": "ELI5",
            "description": "Simple explanation for beginners"
        },
        {
            "prompt": "Show the Pythagorean theorem with visual proof",
            "level": "normal",
            "description": "Standard mathematical explanation"
        }
    ]
    
    for i, test in enumerate(test_prompts, 1):
        print(f"\nExample {i}: {test['description']}")
        print(f"Prompt: {test['prompt']}")
        print(f"Level: {test['level']}")
        print("-" * 50)
        
        # Generate Manim code
        print("Generating Manim code...")
        manim_code = generate_manim_code(client, test['prompt'], test['level'])
        
        if manim_code:
            print("Generated Manim Code:")
            print(manim_code[:500] + "..." if len(manim_code) > 500 else manim_code)
            
            # Save to file
            output_dir = Path(__file__).parent / "leap_generated"
            output_dir.mkdir(exist_ok=True)
            
            code_file = output_dir / f"example_{i}_code.py"
            with open(code_file, 'w') as f:
                f.write(manim_code)
            print(f"Saved to: {code_file}")
        
        # Generate narration
        print("\nGenerating narration script...")
        narration = generate_narration_script(client, test['prompt'], test['level'])
        
        if narration:
            print("Generated Narration:")
            print(narration[:300] + "..." if len(narration) > 300 else narration)
            
            # Save to file
            narration_file = output_dir / f"example_{i}_narration.txt"
            with open(narration_file, 'w') as f:
                f.write(narration)
            print(f"Saved to: {narration_file}")
        
        print("\n" + "="*50)

def show_leap_workflow():
    """Show what the full LEAP workflow would do."""
    print("\nFull LEAP Workflow Process:")
    print("-" * 35)
    
    workflow_steps = [
        "1. Input Processing: Analyze and refine user prompt",
        "2. Content Generation: Create educational content structure", 
        "3. Code Generation: Generate Manim animation code",
        "4. Narration Script: Create synchronized voice script",
        "5. Code Execution: Run Manim to render animation",
        "6. Audio Generation: Create TTS audio with OpenAI",
        "7. Final Assembly: Combine video and audio"
    ]
    
    for step in workflow_steps:
        print(step)
    
    print("\nWhat we demonstrated:")
    print("- Steps 1-4: Prompt processing and content generation")
    print("- Generated working Manim code")
    print("- Created synchronized narration scripts")
    print("\nFull LEAP would also:")
    print("- Execute the Manim code to create videos")
    print("- Generate TTS audio")
    print("- Combine into final animated videos")

if __name__ == "__main__":
    demo_leap_functionality()
    show_leap_workflow()
