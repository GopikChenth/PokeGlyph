@echo off
REM Complete setup script for RTX 3090 training
REM Installs dependencies and runs pre-flight check

echo ============================================================
echo PokéGlyph RTX 3090 - Complete Setup
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8-3.11 from python.org
    pause
    exit /b 1
)

echo [1/3] Checking Python version...
python -c "import sys; v=sys.version_info; print(f'Python {v.major}.{v.minor}.{v.micro}'); exit(0 if (v.major==3 and 8<=v.minor<=11) else 1)"
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Python 3.8-3.11 recommended
    echo You have a different version, proceed with caution
    pause
)

echo.
echo [2/3] Installing dependencies...
echo This will download ~3-4GB and take 5-10 minutes
echo.
choice /C YN /M "Install dependencies now"
if %ERRORLEVEL% EQU 2 (
    echo Skipping dependency installation
    goto :check
)

REM Try installing from requirements.txt first
echo.
echo Installing from requirements.txt...
pip install -r requirements.txt
if %ERRORLEVEL% EQU 0 (
    echo.
    echo Installing PyTorch with CUDA support...
    pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
)

:check
echo.
echo [3/3] Running pre-flight checks...
python check_setup.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================================
    echo SETUP COMPLETE! Ready to train.
    echo ============================================================
    echo.
    echo To start training, run: run_training.bat
    echo.
) else (
    echo.
    echo ============================================================
    echo SETUP INCOMPLETE - Fix errors above
    echo ============================================================
    echo.
    echo If dependency installation failed, try:
    echo   python install_dependencies.py
    echo.
)

pause
