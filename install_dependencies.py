#!/usr/bin/env python3
"""
Install LaTeX and other dependencies for Manim and LEAP
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description):
    """Run a command with description."""
    print(f"\n{description}")
    print("-" * 50)
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print("SUCCESS")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERROR: {e}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False

def install_chocolatey():
    """Install Chocolatey package manager for Windows."""
    print("Installing Chocolatey package manager...")
    
    # Check if chocolatey is already installed
    try:
        subprocess.run("choco --version", shell=True, check=True, capture_output=True)
        print("Chocolatey is already installed")
        return True
    except subprocess.CalledProcessError:
        pass
    
    # Install chocolatey
    install_cmd = '''powershell -Command "Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))"'''
    
    return run_command(install_cmd, "Installing Chocolatey...")

def install_latex():
    """Install LaTeX distribution."""
    print("\nInstalling LaTeX (MiKTeX)...")
    
    # Try to install MiKTeX via chocolatey
    if run_command("choco install miktex -y", "Installing MiKTeX via Chocolatey"):
        return True
    
    # Alternative: Try direct download
    print("Chocolatey installation failed, trying alternative method...")
    print("Please manually install MiKTeX from: https://miktex.org/download")
    return False

def install_ffmpeg():
    """Install FFmpeg for video processing."""
    print("\nInstalling FFmpeg...")
    
    # Try chocolatey first
    if run_command("choco install ffmpeg -y", "Installing FFmpeg via Chocolatey"):
        return True
    
    print("Please manually install FFmpeg from: https://ffmpeg.org/download.html")
    return False

def install_python_packages():
    """Install additional Python packages."""
    packages = [
        "latex2mathml",
        "pycairo",
        "manimpango",
        "pillow",
        "scipy",
        "matplotlib",
        "sympy"
    ]
    
    for package in packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            print(f"Failed to install {package}")

def check_installations():
    """Check if installations were successful."""
    print("\nChecking installations...")
    print("=" * 50)
    
    checks = [
        ("latex --version", "LaTeX"),
        ("ffmpeg -version", "FFmpeg"),
        ("python -c \"import cairo; print('pycairo OK')\"", "PyCairo"),
        ("python -c \"import manim; print('Manim OK')\"", "Manim")
    ]
    
    results = {}
    for cmd, name in checks:
        try:
            subprocess.run(cmd, shell=True, check=True, capture_output=True)
            results[name] = "✓ INSTALLED"
        except subprocess.CalledProcessError:
            results[name] = "✗ MISSING"
    
    for name, status in results.items():
        print(f"{name}: {status}")
    
    return all("INSTALLED" in status for status in results.values())

def main():
    """Main installation function."""
    print("Installing Dependencies for Manim and LEAP")
    print("=" * 50)
    
    # Check if running as administrator
    try:
        is_admin = os.getuid() == 0
    except AttributeError:
        # Windows
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
    
    if not is_admin:
        print("WARNING: Some installations may require administrator privileges")
        print("Consider running as administrator if installations fail")
    
    success_count = 0
    total_steps = 4
    
    # Step 1: Install Chocolatey
    if install_chocolatey():
        success_count += 1
    
    # Step 2: Install LaTeX
    if install_latex():
        success_count += 1
    
    # Step 3: Install FFmpeg
    if install_ffmpeg():
        success_count += 1
    
    # Step 4: Install Python packages
    install_python_packages()
    success_count += 1
    
    # Check installations
    print(f"\nCompleted {success_count}/{total_steps} installation steps")
    
    if check_installations():
        print("\n🎉 All dependencies installed successfully!")
        print("\nYou can now run:")
        print("python -m manim -pql example_1_code.py DerivativeExplanation")
    else:
        print("\n⚠️ Some dependencies are missing")
        print("Manual installation may be required for:")
        print("- MiKTeX: https://miktex.org/download")
        print("- FFmpeg: https://ffmpeg.org/download.html")

if __name__ == "__main__":
    main()
