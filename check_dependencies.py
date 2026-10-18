#!/usr/bin/env python3
"""
Dependency checker for ManimGL video rendering.
Diagnoses what's missing to create the Angle of Attack animation.
"""

import sys
import subprocess
import importlib
from pathlib import Path

def check_python():
    """Check Python version."""
    print(f"Python version: {sys.version}")
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ required for ManimGL")
        return False
    print("✅ Python version OK")
    return True

def check_package(package_name, import_name=None):
    """Check if a Python package is installed."""
    import_name = import_name or package_name
    try:
        mod = importlib.import_module(import_name)
        version = getattr(mod, '__version__', 'unknown')
        print(f"✅ {package_name}: {version}")
        return True
    except ImportError:
        print(f"❌ {package_name}: Not installed")
        return False

def check_ffmpeg():
    """Check FFmpeg availability."""
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ FFmpeg: {version_line}")
            return True
        else:
            print("❌ FFmpeg: Command failed")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
        print("❌ FFmpeg: Not found in PATH")
        return False

def check_latex():
    """Check LaTeX availability."""
    try:
        result = subprocess.run(['latex', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ LaTeX: Available")
            return True
        else:
            print("❌ LaTeX: Command failed")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
        print("❌ LaTeX: Not found in PATH")
        return False

def check_opengl():
    """Check OpenGL support via moderngl."""
    try:
        import moderngl
        # Try to create a context
        ctx = moderngl.create_context(standalone=True)
        print(f"✅ OpenGL: {ctx.info['GL_VERSION']}")
        return True
    except Exception as e:
        print(f"❌ OpenGL/ModernGL: {e}")
        return False

def main():
    print("=== ManimGL Video Rendering Dependency Check ===\n")
    
    checks = []
    
    # Core requirements
    print("## Core Requirements")
    checks.append(check_python())
    checks.append(check_package("manimgl", "manimlib"))
    checks.append(check_package("numpy"))
    checks.append(check_package("moderngl"))
    
    print("\n## Video/Audio Processing")
    checks.append(check_ffmpeg())
    
    print("\n## Text Rendering")
    latex_ok = check_latex()
    checks.append(latex_ok)
    if not latex_ok:
        print("   Note: LaTeX is optional - can use basic text instead")
    
    print("\n## Graphics")
    checks.append(check_opengl())
    
    print("\n## Optional Dependencies")
    check_package("matplotlib")
    check_package("sympy")
    check_package("manimpango")
    check_package("trimesh")  # For CAD bounding boxes
    
    # Summary
    print(f"\n=== Summary ===")
    critical_passed = sum(checks[:5])  # Python, manimgl, numpy, moderngl, ffmpeg
    total_critical = 5
    
    if critical_passed == total_critical:
        print("✅ All critical dependencies satisfied!")
        print("Ready to render Angle of Attack video.")
    else:
        print(f"❌ {total_critical - critical_passed}/{total_critical} critical dependencies missing")
        print("\n## Installation Commands:")
        
        if not checks[1]:  # manimgl
            print("pip install manimgl")
        if not checks[2]:  # numpy
            print("pip install numpy")
        if not checks[3]:  # moderngl
            print("pip install moderngl")
        if not checks[4]:  # ffmpeg
            print("# Install FFmpeg:")
            print("# Windows: Download from https://ffmpeg.org/download.html")
            print("# Or use: winget install FFmpeg")
        if not checks[5]:  # latex
            print("# Install LaTeX (optional):")
            print("# Windows: MiKTeX or TeX Live")

if __name__ == "__main__":
    main()
