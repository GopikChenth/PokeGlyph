#!/bin/bash
# Copy PokéGlyph files to college computer
# Edit variables below

# === EDIT THESE ===
COLLEGE_USER="your_username"
COLLEGE_HOST="192.168.1.100"
LOCAL_PATH="S:/Web Projects/PokéGlyph"  # Windows path
REMOTE_PATH="~/PokéGlyph"               # Linux path on college PC
# ==================

echo "============================================================"
echo "Copying PokéGlyph to College Computer"
echo "============================================================"
echo ""
echo "From: $LOCAL_PATH"
echo "To:   $COLLEGE_USER@$COLLEGE_HOST:$REMOTE_PATH"
echo ""

# Create remote directory
echo "Creating remote directory..."
ssh "$COLLEGE_USER@$COLLEGE_HOST" "mkdir -p $REMOTE_PATH"

echo ""
echo "Copying files (this may take a few minutes)..."
echo ""

# Copy only needed folders
scp -r "$LOCAL_PATH/3090" "$COLLEGE_USER@$COLLEGE_HOST:$REMOTE_PATH/"
scp -r "$LOCAL_PATH/src" "$COLLEGE_USER@$COLLEGE_HOST:$REMOTE_PATH/"
scp -r "$LOCAL_PATH/data" "$COLLEGE_USER@$COLLEGE_HOST:$REMOTE_PATH/"

echo ""
echo "============================================================"
echo "✓ Files copied successfully!"
echo "============================================================"
echo ""
echo "Next steps:"
echo "1. Connect: ./ssh_connect.sh"
echo "2. Or start training: ./ssh_train.sh"
echo ""
