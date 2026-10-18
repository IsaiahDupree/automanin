#!/usr/bin/env python3
"""
Test LEAP with example prompts - demonstrates different capabilities
"""

import os
import sys
import subprocess
from pathlib import Path

def run_leap_command(prompt, level="normal", quality="low", voice="nova"):
    """Run LEAP with a specific prompt and settings."""
    leap_backend = Path(__file__).parent / "leap" / "backend"
    
    cmd = [
        sys.executable, "-m", "leap.main", "run",
        prompt,
        "--level", level,
        "--quality", quality,
        "--voice", voice
    ]
    
    print(f"\n{'='*60}")
    print(f"Running LEAP with:")
    print(f"Prompt: {prompt}")
    print(f"Level: {level}, Quality: {quality}, Voice: {voice}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(
            cmd,
            cwd=leap_backend,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        print("STDOUT:")
        print(result.stdout)
        
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
            
        print(f"Exit code: {result.returncode}")
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("Command timed out after 5 minutes")
        return False
    except Exception as e:
        print(f"Error running command: {e}")
        return False

def main():
    """Run various LEAP examples."""
    
    # Check if API key is set
    env_file = Path(__file__).parent / "leap" / ".env"
    if env_file.exists():
        with open(env_file) as f:
            content = f.read()
            if "your_openai_api_key_here" in content:
                print("⚠️  Please add your OpenAI API key to leap/.env first!")
                print("Replace 'your_openai_api_key_here' with your actual API key")
                return
    
    print("🚀 Testing LEAP with Example Prompts")
    print("This will generate animations for different topics and levels")
    
    # Example prompts to test
    examples = [
        {
            "prompt": "Explain what a derivative is in calculus",
            "level": "ELI5",
            "description": "Simple explanation suitable for beginners"
        },
        {
            "prompt": "Show how the Pythagorean theorem works with a visual proof",
            "level": "normal", 
            "description": "Standard mathematical explanation"
        },
        {
            "prompt": "Demonstrate the relationship between sine and cosine waves",
            "level": "advanced",
            "description": "Advanced mathematical concepts"
        }
    ]
    
    successful_runs = 0
    
    for i, example in enumerate(examples, 1):
        print(f"\n🎬 Example {i}/3: {example['description']}")
        
        success = run_leap_command(
            prompt=example["prompt"],
            level=example["level"],
            quality="low",  # Use low quality for faster testing
            voice="nova"
        )
        
        if success:
            successful_runs += 1
            print("✅ Animation generated successfully!")
        else:
            print("❌ Animation generation failed")
        
        print(f"\nProgress: {successful_runs}/{i} successful")
    
    print(f"\n🎯 Final Results: {successful_runs}/{len(examples)} animations generated successfully")
    
    if successful_runs > 0:
        generated_dir = Path(__file__).parent / "leap" / "generated"
        print(f"\n📁 Check generated content in: {generated_dir}")
        print("Look for:")
        print("- Videos in: generated/videos/")
        print("- Code in: generated/code/")
        print("- Audio in: generated/audio/")

if __name__ == "__main__":
    main()
