@echo off
echo Setting up Manim development environment...

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.10 from https://python.org
    pause
    exit /b 1
)

REM Create virtual environment
echo Creating virtual environment...
python -m venv manim-venv

REM Activate virtual environment
echo Activating virtual environment...
call manim-venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install wheel and setuptools first
echo Installing build tools...
pip install wheel setuptools

REM Install manim in development mode
echo Installing manim in development mode...
cd manim
pip install -e .
cd ..

REM Install additional development dependencies
echo Installing development dependencies...
pip install -r requirements-dev.txt

echo.
echo Environment setup complete!
echo.
echo To activate the environment in the future, run:
echo   manim-venv\Scripts\activate.bat
echo.
echo To test the installation, run:
echo   cd manim
echo   manimgl example_scenes.py OpeningManimExample
echo.
pause
