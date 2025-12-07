#!/bin/bash
# Download trained model from college computer
# Edit variables below

# === EDIT THESE ===
COLLEGE_USER="your_username"
COLLEGE_HOST="192.168.1.100"
REMOTE_MODEL="~/PokéGlyph/models/checkpoints/best_model_3090.pt"
LOCAL_PATH="S:/Web Projects/PokéGlyph/models/checkpoints/"
# ==================

echo "============================================================"
echo "Downloading Trained Model"
echo "============================================================"
echo ""
echo "From: $COLLEGE_USER@$COLLEGE_HOST:$REMOTE_MODEL"
echo "To:   $LOCAL_PATH"
echo ""

# Create local directory if needed
mkdir -p "$LOCAL_PATH"

# Download with progress
scp -v "$COLLEGE_USER@$COLLEGE_HOST:$REMOTE_MODEL" "$LOCAL_PATH"

if [ $? -eq 0 ]; then
    echo ""
    echo "============================================================"
    echo "✓ Model downloaded successfully!"
    echo "============================================================"
    echo ""
    echo "Location: $LOCAL_PATH/best_model_3090.pt"
    echo ""
    echo "You can now use it:"
    echo "  pokegen pikachu"
    echo ""
else
    echo ""
    echo "✗ Download failed!"
    echo ""
    echo "Check:"
    echo "  1. Training is complete"
    echo "  2. Model file exists on college PC"
    echo "  3. SSH connection is working"
    echo ""
fi
