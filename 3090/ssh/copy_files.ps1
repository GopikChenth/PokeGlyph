# Copy files to college computer - Windows PowerShell
# Edit variables below

# === EDIT THESE ===
$COLLEGE_USER = "your_username"
$COLLEGE_HOST = "192.168.1.100"
$LOCAL_PATH = "S:\Web Projects\PokéGlyph"
$REMOTE_PATH = "~/PokéGlyph"
# ==================

Write-Host "============================================================"
Write-Host "Copying PokéGlyph to College Computer"
Write-Host "============================================================"
Write-Host ""
Write-Host "From: $LOCAL_PATH"
Write-Host "To:   $COLLEGE_USER@$COLLEGE_HOST`:$REMOTE_PATH"
Write-Host ""

# Create remote directory
Write-Host "Creating remote directory..."
ssh "$COLLEGE_USER@$COLLEGE_HOST" "mkdir -p $REMOTE_PATH"

Write-Host ""
Write-Host "Copying files (this may take a few minutes)..."
Write-Host ""

# Copy folders using SCP
scp -r "$LOCAL_PATH\3090" "${COLLEGE_USER}@${COLLEGE_HOST}:${REMOTE_PATH}/"
scp -r "$LOCAL_PATH\src" "${COLLEGE_USER}@${COLLEGE_HOST}:${REMOTE_PATH}/"
scp -r "$LOCAL_PATH\data" "${COLLEGE_USER}@${COLLEGE_HOST}:${REMOTE_PATH}/"

Write-Host ""
Write-Host "============================================================"
Write-Host "Files copied successfully!"
Write-Host "============================================================"
Write-Host ""
Write-Host "Next: Run .\ssh_train.ps1 to start training"
Write-Host ""
