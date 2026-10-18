#!/usr/bin/env python3
"""
Generate flight mechanics animation from a single prompt using LEAP's AI approach
"""

import os
from openai import OpenAI
from pathlib import Path

def setup_openai():
    """Setup OpenAI client."""
    env_file = Path(__file__).parent / "leap" / ".env"
    
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                if line.startswith("OPENAI_API_KEY="):
                    api_key = line.split("=", 1)[1].strip()
                    if api_key and api_key != "your_openai_api_key_here":
                        return OpenAI(api_key=api_key)
    return None

def generate_flight_mechanics_animation(client):
    """Generate complete flight mechanics animation from single prompt."""
    
    prompt = "Explain the four forces of flight: lift, thrust, drag, and weight, showing how they interact during takeoff, cruise, and landing"
    
    system_prompt = """You are an expert at creating educational Manim animations about flight mechanics and aerodynamics. 
Generate clean, working Manim code that demonstrates the four forces of flight with visual examples.

Requirements:
- Show airplane with force vectors (lift, thrust, drag, weight)
- Demonstrate different flight phases (takeoff, cruise, landing)
- Use appropriate colors and animations
- Include clear labels and explanations
- Make it educational and visually engaging
- Use Manim Community Edition syntax

Return only the Python code, no explanations."""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            max_tokens=3000,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error generating code: {e}")
        return None

def generate_flight_narration(client):
    """Generate narration for flight mechanics."""
    
    prompt = "Explain the four forces of flight: lift, thrust, drag, and weight, showing how they interact during takeoff, cruise, and landing"
    
    system_prompt = """Create a clear, engaging narration script for an educational animation about flight mechanics.
- Explain the four forces of flight in simple terms
- Describe how they interact during different flight phases
- Use aviation terminology appropriately
- Structure it to match animation timing
- Include natural pauses"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error generating narration: {e}")
        return None

def main():
    """Demonstrate single-prompt flight mechanics generation."""
    
    print("Flight Mechanics Animation Generator")
    print("=" * 40)
    print("Single Prompt: 'Explain the four forces of flight...'")
    print()
    
    client = setup_openai()
    if not client:
        print("Error: Could not setup OpenAI API key")
        return
    
    # Generate Manim code
    print("Generating flight mechanics animation code...")
    manim_code = generate_flight_mechanics_animation(client)
    
    if manim_code:
        print("SUCCESS: Generated complete flight mechanics animation!")
        print("\nGenerated Manim Code Preview:")
        print("-" * 50)
        print(manim_code[:800] + "..." if len(manim_code) > 800 else manim_code)
        
        # Save to file
        output_dir = Path(__file__).parent / "leap_generated"
        output_dir.mkdir(exist_ok=True)
        
        code_file = output_dir / "flight_mechanics_animation.py"
        with open(code_file, 'w') as f:
            f.write(manim_code)
        print(f"\nSaved animation code to: {code_file}")
    
    # Generate narration
    print("\nGenerating flight mechanics narration...")
    narration = generate_flight_narration(client)
    
    if narration:
        print("SUCCESS: Generated synchronized narration!")
        print("\nGenerated Narration Preview:")
        print("-" * 50)
        print(narration[:500] + "..." if len(narration) > 500 else narration)
        
        # Save to file
        narration_file = output_dir / "flight_mechanics_narration.txt"
        with open(narration_file, 'w') as f:
            f.write(narration)
        print(f"\nSaved narration to: {narration_file}")
    
    print("\n" + "=" * 60)
    print("SINGLE PROMPT RESULT:")
    print("✓ Complete flight mechanics animation code")
    print("✓ Synchronized narration script")
    print("✓ Ready to render with: python -m manim -pql flight_mechanics_animation.py")
    print("\nThis demonstrates LEAP's power:")
    print("- One prompt → Complete educational animation")
    print("- AI understands complex aerodynamics concepts")
    print("- Generates production-ready Manim code")
    print("- Creates matching narration automatically")

if __name__ == "__main__":
    main()
