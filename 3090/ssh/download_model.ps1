# Download model - Windows PowerShell
# Edit variables below

# === EDIT THESE ===
$COLLEGE_USER = "your_username"
$COLLEGE_HOST = "192.168.1.100"
$REMOTE_MODEL = "~/PokéGlyph/models/checkpoints/best_model_3090.pt"
$LOCAL_PATH = "S:\Web Projects\PokéGlyph\models\checkpoints\"
# ==================

Write-Host "============================================================"
Write-Host "Downloading Trained Model"
Write-Host "============================================================"
Write-Host ""
Write-Host "From: $COLLEGE_USER@$COLLEGE_HOST`:$REMOTE_MODEL"
Write-Host "To:   $LOCAL_PATH"
Write-Host ""

# Create local directory
New-Item -ItemType Directory -Force -Path $LOCAL_PATH | Out-Null

# Download
scp "${COLLEGE_USER}@${COLLEGE_HOST}:${REMOTE_MODEL}" "$LOCAL_PATH"

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "============================================================"
    Write-Host "Model downloaded successfully!"
    Write-Host "============================================================"
    Write-Host ""
    Write-Host "Location: $LOCAL_PATH\best_model_3090.pt"
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "Download failed! Check connection and file path."
    Write-Host ""
}
