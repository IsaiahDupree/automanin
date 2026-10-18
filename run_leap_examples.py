#!/usr/bin/env python3
"""
Simple LEAP example runner without encoding issues
"""

import os
import sys
import subprocess
from pathlib import Path

def check_api_key():
    """Check if OpenAI API key is configured."""
    env_file = Path(__file__).parent / "leap" / ".env"
    if env_file.exists():
        with open(env_file) as f:
            content = f.read()
            if "your_openai_api_key_here" in content:
                print("Please add your OpenAI API key to leap/.env first!")
                print("Replace 'your_openai_api_key_here' with your actual API key")
                return False
    return True

def run_single_example():
    """Run a single LEAP example to test functionality."""
    leap_backend = Path(__file__).parent / "leap" / "backend"
    
    # Simple test prompt
    prompt = "Explain what a derivative is in calculus with a simple example"
    
    cmd = [
        sys.executable, "-m", "leap.main", "run",
        prompt,
        "--level", "normal",
        "--quality", "low",
        "--voice", "nova"
    ]
    
    print("Running LEAP with example prompt:")
    print(f"'{prompt}'")
    print("Level: normal, Quality: low")
    print("-" * 50)
    
    try:
        # Run the command
        result = subprocess.run(
            cmd,
            cwd=leap_backend,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        print(f"Command completed with exit code: {result.returncode}")
        
        if result.returncode == 0:
            print("SUCCESS: Animation generated!")
            
            # Check for generated files
            generated_dir = leap_backend / "generated"
            if generated_dir.exists():
                print(f"Generated files location: {generated_dir}")
                
                # List generated content
                for subdir in ["videos", "code", "audio"]:
                    subdir_path = generated_dir / subdir
                    if subdir_path.exists():
                        files = list(subdir_path.glob("*"))
                        if files:
                            print(f"- {subdir}/: {len(files)} files")
        else:
            print("FAILED: Animation generation failed")
            
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("ERROR: Command timed out after 5 minutes")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def show_more_examples():
    """Show additional example prompts you can try."""
    print("\nMore example prompts you can try:")
    print("=" * 40)
    
    examples = [
        "Explain the Pythagorean theorem with visual proof",
        "Show how sine and cosine waves relate to circles", 
        "Demonstrate what limits mean in calculus",
        "Explain how neural networks learn through backpropagation",
        "Show the concept of eigenvectors and eigenvalues",
        "Demonstrate integration as area under curves"
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"{i}. {example}")
    
    print("\nTo run any of these:")
    print("cd leap/backend")
    print("python -m leap.main run 'Your chosen prompt'")
    
    print("\nDifferent explanation levels:")
    print("--level ELI5     (simple explanations)")
    print("--level normal   (standard explanations)")  
    print("--level advanced (detailed explanations)")

def main():
    """Main function."""
    print("LEAP Example Runner")
    print("=" * 30)
    
    # Check API key
    if not check_api_key():
        return
    
    print("Testing LEAP with a sample prompt...")
    
    # Run single example
    success = run_single_example()
    
    if success:
        print("\nLEAP is working correctly!")
        show_more_examples()
    else:
        print("\nTroubleshooting:")
        print("1. Make sure your OpenAI API key is valid")
        print("2. Check that all dependencies are installed")
        print("3. Try running manually: cd leap/backend && python -m leap.main run 'test prompt'")

if __name__ == "__main__":
    main()
