#!/bin/bash
# Quick SSH connection and training starter script
# Edit the variables below with your details

# === EDIT THESE ===
COLLEGE_USER="your_username"        # Your college computer username
COLLEGE_HOST="192.168.1.100"        # IP address or hostname
REMOTE_PATH="~/PokéGlyph/3090"      # Path on college computer
# ==================

echo "============================================================"
echo "SSH Remote Training - Quick Starter"
echo "============================================================"
echo ""
echo "This will:"
echo "1. Connect to college computer via SSH"
echo "2. Start a tmux session"
echo "3. Run training"
echo "4. You can safely disconnect (training continues)"
echo ""
echo "Connecting to: $COLLEGE_USER@$COLLEGE_HOST"
echo ""

# Connect and run commands
ssh -t "$COLLEGE_USER@$COLLEGE_HOST" << 'ENDSSH'
# Check if tmux session exists
if tmux has-session -t pokeglyph 2>/dev/null; then
    echo "✓ Found existing session! Attaching..."
    tmux attach -t pokeglyph
else
    echo "Creating new tmux session..."
    tmux new -s pokeglyph -d
    
    # Send commands to tmux session
    tmux send-keys -t pokeglyph "cd $REMOTE_PATH" C-m
    tmux send-keys -t pokeglyph "echo 'Starting training...'" C-m
    tmux send-keys -t pokeglyph "./run_training.sh" C-m
    
    # Attach to session
    tmux attach -t pokeglyph
fi
ENDSSH

echo ""
echo "============================================================"
echo "Disconnected from SSH"
echo "Training is still running on college computer!"
echo ""
echo "To reconnect: ./ssh_connect.sh"
echo "============================================================"
