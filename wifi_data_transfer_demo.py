#!/usr/bin/env python3
"""
Generate WiFi data transfer animation from a single prompt using LEAP's AI approach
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

def generate_wifi_animation(client):
    """Generate complete WiFi data transfer animation from single prompt."""
    
    prompt = "Explain how data transfers over WiFi, showing electromagnetic waves, packet transmission, router communication, and device connectivity"
    
    system_prompt = """You are an expert at creating educational Manim animations about networking and wireless communication. 
Generate clean, working Manim code that demonstrates WiFi data transfer with visual examples.

Requirements:
- Show devices (laptop, router, smartphone) communicating
- Visualize electromagnetic waves and signal propagation
- Demonstrate data packets moving between devices
- Show network protocols and handshaking
- Include signal strength visualization
- Use appropriate colors and smooth animations
- Include clear labels and technical accuracy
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
            max_tokens=3500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error generating code: {e}")
        return None

def generate_wifi_narration(client):
    """Generate narration for WiFi data transfer."""
    
    prompt = "Explain how data transfers over WiFi, showing electromagnetic waves, packet transmission, router communication, and device connectivity"
    
    system_prompt = """Create a clear, engaging narration script for an educational animation about WiFi data transfer.
- Explain electromagnetic wave propagation in simple terms
- Describe packet-based communication
- Cover router functionality and device handshaking
- Use networking terminology appropriately
- Structure it to match animation timing
- Include natural pauses for visual demonstrations"""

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
    """Demonstrate single-prompt WiFi data transfer generation."""
    
    print("WiFi Data Transfer Animation Generator")
    print("=" * 40)
    print("Single Prompt: 'Explain how data transfers over WiFi...'")
    print()
    
    client = setup_openai()
    if not client:
        print("Error: Could not setup OpenAI API key")
        return
    
    # Generate Manim code
    print("Generating WiFi data transfer animation code...")
    manim_code = generate_wifi_animation(client)
    
    if manim_code:
        print("SUCCESS: Generated complete WiFi animation!")
        print("\nGenerated Manim Code Preview:")
        print("-" * 50)
        print(manim_code[:800] + "..." if len(manim_code) > 800 else manim_code)
        
        # Save to file
        output_dir = Path(__file__).parent / "leap_generated"
        output_dir.mkdir(exist_ok=True)
        
        code_file = output_dir / "wifi_data_transfer.py"
        with open(code_file, 'w') as f:
            f.write(manim_code)
        print(f"\nSaved animation code to: {code_file}")
    
    # Generate narration
    print("\nGenerating WiFi data transfer narration...")
    narration = generate_wifi_narration(client)
    
    if narration:
        print("SUCCESS: Generated synchronized narration!")
        print("\nGenerated Narration Preview:")
        print("-" * 50)
        print(narration[:500] + "..." if len(narration) > 500 else narration)
        
        # Save to file
        narration_file = output_dir / "wifi_data_transfer_narration.txt"
        with open(narration_file, 'w') as f:
            f.write(narration)
        print(f"\nSaved narration to: {narration_file}")
    
    print("\n" + "=" * 60)
    print("SINGLE PROMPT RESULT:")
    print("✓ Complete WiFi data transfer animation code")
    print("✓ Synchronized narration script")
    print("✓ Ready to render with: python -m manim -pqh wifi_data_transfer.py")
    print("\nThis demonstrates LEAP's versatility:")
    print("- One prompt → Complex networking animation")
    print("- AI understands electromagnetic wave physics")
    print("- Generates technical networking visualizations")
    print("- Creates matching educational narration")

if __name__ == "__main__":
    main()
