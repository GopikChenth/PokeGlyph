#!/bin/bash
# Simple SSH connection script
# Edit variables below

# === EDIT THESE ===
COLLEGE_USER="your_username"
COLLEGE_HOST="192.168.1.100"
# ==================

echo "Connecting to $COLLEGE_USER@$COLLEGE_HOST..."
ssh "$COLLEGE_USER@$COLLEGE_HOST"
