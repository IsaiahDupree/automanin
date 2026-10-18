# 3Blue1Brown Style Educational Animation System

An advanced automation pipeline for creating educational animations using Manim, with enhanced PDF processing, AI-powered content segmentation, and multi-platform video generation capabilities.

## Available Animation Libraries

### 1. ManimGL (3Blue1Brown's Original)
- **Repository**: `./manim/` (cloned from https://github.com/3b1b/manim)
- **Package**: `manimgl` 
- **Python**: 3.7+ required
- **Best for**: High-quality mathematical animations, complex transformations

### 2. Alternative Libraries Researched
- **Manim Community Edition**: More stable, community-maintained
- **Peeps**: Blender-based alternative with 3D capabilities
- **Matplotlib Animation**: Lightweight for simple 2D animations
- **Plotly**: Interactive web-based animations

## Environment Setup

### Quick Setup (Recommended)
Run the setup script for your system:

**PowerShell:**
```powershell
.\setup_environment.ps1
```

**Command Prompt:**
```batch
setup_environment.bat
```

### Manual Setup
1. Create virtual environment:
   ```bash
   python -m venv manim-venv
   ```

2. Activate environment:
   ```bash
   # Windows
   manim-venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   cd manim
   pip install -e .
   ```

## Key Dependencies
- **moderngl**: OpenGL graphics
- **numpy**: Mathematical operations
- **matplotlib**: Plotting capabilities
- **sympy**: Symbolic mathematics
- **manimpango**: Text rendering
- **PyOpenGL**: OpenGL bindings
- **scipy**: Scientific computing

## System Requirements
- **Python**: 3.7 or higher (3.10 recommended)
- **FFmpeg**: Video encoding
- **OpenGL**: Graphics rendering
- **LaTeX**: Mathematical typesetting (optional)

## Testing the Installation
```bash
cd manim
manimgl example_scenes.py OpeningManimExample
```

## 🚀 Enhanced Features

### Thermodynamics Animation Pipeline
- **Enhanced PDF Processing**: Advanced text extraction using pymupdf4llm with streaming capabilities
- **AI-Powered Content Segmentation**: Intelligent chapter and topic breakdown for educational content
- **Multi-Platform Generation**: Automated creation of YouTube, TikTok, and Instagram optimized videos
- **Professional Narration**: TTS integration with synchronized audio-visual content
- **Template System**: Reusable animation templates for consistent educational content

### Generated Content
- **80+ Video Segments**: Complete thermodynamics course content from Chapter 3 "Properties of Pure Substances"
- **Platform Optimization**: Custom dimensions and formats for different social media platforms
- **Enhanced Visualizations**: Advanced Manim animations with thermodynamics-specific graphics
- **Metadata Integration**: Complete content packages with scripts, narration, and technical details

## Project Structure
```
3brown1blue/
├── manim/                           # 3Blue1Brown's manim library
├── src/                            # Core animation system
│   ├── core/                       # Animation engine components
│   ├── pipeline/                   # PDF processing and automation
│   └── education/                  # Educational animation scenes
├── thermodynamics_animations_enhanced/  # Generated content
│   ├── youtube/                    # YouTube format videos (8 segments)
│   ├── tiktok/                     # TikTok format videos (6 segments)
│   └── instagram/                  # Instagram format videos (6 segments)
├── leap/                           # LEAP AI animation system
├── extracted_content/              # Processed educational content
├── enhanced_thermodynamics_pipeline.py  # Main automation pipeline
├── environment.yml                 # Conda environment
├── requirements-*.txt              # Python dependencies
└── README.md                      # This file
```

## Usage Examples
The `manim/example_scenes.py` file contains various examples including:
- Linear transformations
- Complex plane mappings
- Mathematical function animations
- Text and LaTeX rendering

## Build Configuration
The project includes proper wheel building configuration in `pyproject.toml` ensuring:
- Correct Python version targeting
- Proper dependency management
- Development tool integration
- Cross-platform compatibility
