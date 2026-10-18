#!/usr/bin/env python3
"""
Quick setup script to install LEAP dependencies and test the installation.
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, cwd=None):
    """Run a command and return success status."""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ {cmd}")
            return True
        else:
            print(f"✗ {cmd}")
            print(f"Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ {cmd}")
        print(f"Exception: {e}")
        return False

def main():
    """Main setup function."""
    print("Setting up LEAP...")
    
    leap_dir = Path(__file__).parent / "leap"
    backend_dir = leap_dir / "backend"
    
    if not leap_dir.exists():
        print("LEAP directory not found. Please run from the correct directory.")
        return False
    
    print(f"Working in: {leap_dir}")
    
    # Install backend dependencies
    print("\nInstalling backend dependencies...")
    if not run_command("pip install -r requirements.txt", cwd=backend_dir):
        print("Failed to install backend dependencies")
        return False
    
    # Install LEAP package in development mode
    print("\nInstalling LEAP package...")
    if not run_command("pip install -e .", cwd=backend_dir):
        print("Failed to install LEAP package")
        return False
    
    print("\nLEAP setup complete!")
    print("\nNext steps:")
    print("1. Add your OpenAI API key to leap/.env")
    print("2. Test with: cd leap/backend && python -m leap.main run 'Explain calculus derivatives'")
    print("3. Or use the workflow visualization: python -m leap.main visualize-workflow")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
