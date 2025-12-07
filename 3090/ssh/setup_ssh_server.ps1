# Auto-SSH Server Setup for Windows
# This script sets up SSH server to start automatically when Windows boots

Write-Host "============================================================"
Write-Host "Setting up SSH Server for Auto-Start on Windows"
Write-Host "============================================================"
Write-Host ""

# Check if running as administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    Write-Host "Then run this script again." -ForegroundColor Yellow
    pause
    exit 1
}

Write-Host "[1/5] Checking if OpenSSH Server is installed..." -ForegroundColor Cyan

# Check if OpenSSH Server is installed
$sshServer = Get-WindowsCapability -Online | Where-Object Name -like 'OpenSSH.Server*'

if ($sshServer.State -ne "Installed") {
    Write-Host "  Installing OpenSSH Server..." -ForegroundColor Yellow
    Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
    Write-Host "  ✓ OpenSSH Server installed" -ForegroundColor Green
} else {
    Write-Host "  ✓ OpenSSH Server already installed" -ForegroundColor Green
}

Write-Host ""
Write-Host "[2/5] Configuring SSH service..." -ForegroundColor Cyan

# Start the sshd service
Start-Service sshd -ErrorAction SilentlyContinue

# Set SSH to start automatically on boot
Set-Service -Name sshd -StartupType 'Automatic'
Write-Host "  ✓ SSH service set to start automatically on boot" -ForegroundColor Green

Write-Host ""
Write-Host "[3/5] Configuring Windows Firewall..." -ForegroundColor Cyan

# Configure firewall rule for SSH
$firewallRule = Get-NetFirewallRule -Name "OpenSSH-Server-In-TCP" -ErrorAction SilentlyContinue

if ($null -eq $firewallRule) {
    New-NetFirewallRule -Name 'OpenSSH-Server-In-TCP' -DisplayName 'OpenSSH Server (sshd)' -Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22
    Write-Host "  ✓ Firewall rule created" -ForegroundColor Green
} else {
    Set-NetFirewallRule -Name 'OpenSSH-Server-In-TCP' -Enabled True
    Write-Host "  ✓ Firewall rule already exists and enabled" -ForegroundColor Green
}

Write-Host ""
Write-Host "[4/5] Getting connection information..." -ForegroundColor Cyan

# Get IP address
$ipAddress = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.PrefixOrigin -eq "Dhcp" -or $_.PrefixOrigin -eq "Manual"} | Select-Object -First 1).IPAddress

# Get username
$username = $env:USERNAME

Write-Host ""
Write-Host "  Your SSH Connection Details:" -ForegroundColor Yellow
Write-Host "  ============================" -ForegroundColor Yellow
Write-Host "  IP Address: $ipAddress" -ForegroundColor White
Write-Host "  Username:   $username" -ForegroundColor White
Write-Host ""
Write-Host "  Connect from another PC using:" -ForegroundColor Yellow
Write-Host "  ssh $username@$ipAddress" -ForegroundColor Green
Write-Host ""

Write-Host "[5/5] Testing SSH service..." -ForegroundColor Cyan

# Check service status
$serviceStatus = Get-Service sshd

if ($serviceStatus.Status -eq "Running") {
    Write-Host "  ✓ SSH service is running" -ForegroundColor Green
} else {
    Write-Host "  ✗ SSH service is not running" -ForegroundColor Red
    Write-Host "  Attempting to start..." -ForegroundColor Yellow
    Start-Service sshd
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "SSH Server Setup Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "What happens now:" -ForegroundColor Cyan
Write-Host "  ✓ SSH server starts automatically when this PC boots" -ForegroundColor White
Write-Host "  ✓ You can connect remotely from any computer" -ForegroundColor White
Write-Host "  ✓ Firewall is configured to allow SSH connections" -ForegroundColor White
Write-Host ""
Write-Host "To connect from your home PC:" -ForegroundColor Yellow
Write-Host "  ssh $username@$ipAddress" -ForegroundColor Green
Write-Host ""
Write-Host "Save these details! You'll need them from home." -ForegroundColor Yellow
Write-Host ""

# Save connection info to file
$connectionInfo = @"
SSH Connection Information for this PC
======================================

IP Address: $ipAddress
Username:   $username
Password:   (your Windows login password)

Connect from home using:
  ssh $username@$ipAddress

Or use in the scripts:
  Edit 3090/ssh/copy_files.ps1
  Edit 3090/ssh/ssh_train.ps1
  
  Change:
    `$COLLEGE_USER = "$username"
    `$COLLEGE_HOST = "$ipAddress"

Note: If IP address changes, re-run this script to get the new IP.
"@

$connectionInfo | Out-File -FilePath "SSH_Connection_Info.txt" -Encoding UTF8
Write-Host "Connection details saved to: SSH_Connection_Info.txt" -ForegroundColor Cyan
Write-Host ""

pause
