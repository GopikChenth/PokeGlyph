@echo off
REM Auto-run script for Windows with RTX 3090

echo ============================================================
echo PokéGlyph RTX 3090 Training
echo ============================================================
echo.

REM Activate virtual environment if it exists
IF EXIST "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) ELSE IF EXIST "..\venv\Scripts\activate.bat" (
    call ..\venv\Scripts\activate.bat
)

REM Check if dependencies are installed
python -c "import torch" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Dependencies not installed!
    echo.
    choice /C YN /M "Run setup to install dependencies"
    if %ERRORLEVEL% EQU 1 (
        call setup.bat
        if %ERRORLEVEL% NEQ 0 exit /b 1
    ) else (
        echo Continuing without setup...
    )
    echo.
)

REM Run pre-flight checks
echo Running pre-flight checks...
python check_setup.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Pre-flight checks failed! Fix the errors above.
    pause
    exit /b 1
)

echo.
echo ========================================
echo All checks passed! Starting training...
echo ========================================
echo.

REM Start training
python train_3090.py

echo.
if %ERRORLEVEL% EQU 0 (
    echo ========================================
    echo Training completed successfully!
    echo ========================================
) else (
    echo ========================================
    echo Training failed with errors!
    echo ========================================
)

REM Notify when complete
echo Training complete! Check models\checkpoints\best_model_3090.pt
pause
