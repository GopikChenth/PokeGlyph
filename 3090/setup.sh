#!/bin/bash
# Complete setup script for RTX 3090 training
# Installs dependencies and runs pre-flight check

echo "============================================================"
echo "PokéGlyph RTX 3090 - Complete Setup"
echo "============================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8-3.11"
    exit 1
fi

echo "[1/3] Checking Python version..."
python3 -c "import sys; v=sys.version_info; print(f'Python {v.major}.{v.minor}.{v.micro}'); exit(0 if (v.major==3 and 8<=v.minor<=11) else 1)"
if [ $? -ne 0 ]; then
    echo "WARNING: Python 3.8-3.11 recommended"
    echo "You have a different version, proceed with caution"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo ""
echo "[2/3] Installing dependencies..."
echo "This will download ~3-4GB and take 5-10 minutes"
echo ""
read -p "Install dependencies now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    # Try installing from requirements.txt
    echo ""
    echo "Installing from requirements.txt..."
    pip3 install -r requirements.txt
    
    # Install PyTorch with CUDA
    echo ""
    echo "Installing PyTorch with CUDA support..."
    pip3 install torch torchvision --index-url https://download.pytorch.org/whl/cu118
fi

echo ""
echo "[3/3] Running pre-flight checks..."
python3 check_setup.py

if [ $? -eq 0 ]; then
    echo ""
    echo "============================================================"
    echo "SETUP COMPLETE! Ready to train."
    echo "============================================================"
    echo ""
    echo "To start training, run: ./run_training.sh"
    echo ""
else
    echo ""
    echo "============================================================"
    echo "SETUP INCOMPLETE - Fix errors above"
    echo "============================================================"
    echo ""
    echo "If dependency installation failed, try:"
    echo "  python3 install_dependencies.py"
    echo ""
fi
