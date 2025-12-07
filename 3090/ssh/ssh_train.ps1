# SSH Remote Training - Windows PowerShell Edition
# Edit variables below

# === EDIT THESE ===
$COLLEGE_USER = "your_username"
$COLLEGE_HOST = "192.168.1.100"
$REMOTE_PATH = "~/PokéGlyph/3090"
# ==================

Write-Host "============================================================"
Write-Host "SSH Remote Training - Quick Starter (Windows)"
Write-Host "============================================================"
Write-Host ""
Write-Host "Connecting to: $COLLEGE_USER@$COLLEGE_HOST"
Write-Host ""
Write-Host "After connecting:"
Write-Host "  1. Start tmux: tmux new -s pokeglyph"
Write-Host "  2. Run: cd $REMOTE_PATH && ./run_training.sh"
Write-Host "  3. Detach: Ctrl+B, then D"
Write-Host ""

# Connect via SSH
ssh "$COLLEGE_USER@$COLLEGE_HOST"
