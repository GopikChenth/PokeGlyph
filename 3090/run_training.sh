#!/bin/bash
# Auto-run script for Linux/Mac with RTX 3090

echo "============================================================"
echo "PokéGlyph RTX 3090 Training"
echo "============================================================"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
elif [ -d "../venv" ]; then
    source ../venv/bin/activate
fi

# Check if dependencies are installed
python3 -c "import torch" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "WARNING: Dependencies not installed!"
    echo ""
    read -p "Run setup to install dependencies? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        bash setup.sh
        if [ $? -ne 0 ]; then
            exit 1
        fi
    else
        echo "Continuing without setup..."
    fi
    echo ""
fi

# Run pre-flight checks
echo "Running pre-flight checks..."
python3 check_setup.py
if [ $? -ne 0 ]; then
    echo ""
    echo "Pre-flight checks failed! Fix the errors above."
    exit 1
fi

echo ""
echo "========================================"
echo "All checks passed! Starting training..."
echo "========================================"
echo ""

# Start training
python3 train_3090.py

# Check exit status
if [ $? -eq 0 ]; then
    echo ""
    echo "========================================"
    echo "Training completed successfully!"
    echo "========================================"
else
    echo ""
    echo "========================================"
    echo "Training failed with errors!"
    echo "========================================"
fi

# Notify when complete
echo "Training complete! Check models/checkpoints/best_model_3090.pt"
