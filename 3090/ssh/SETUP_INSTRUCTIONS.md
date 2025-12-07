# Quick SSH Server Setup Instructions

## 🚀 One-Time Setup on College PC (Windows with RTX 3090)

### Run This Script on the College Computer:

1. **Copy this folder to the college PC**
2. **Right-click PowerShell** → **Run as Administrator**
3. **Run:**
   ```powershell
   cd path\to\PokéGlyph\3090\ssh
   .\setup_ssh_server.ps1
   ```

This will:
- ✅ Install SSH Server on Windows
- ✅ Set it to start automatically when PC boots
- ✅ Configure Windows Firewall
- ✅ Show you the connection details
- ✅ Save connection info to `SSH_Connection_Info.txt`

---

## 📝 What You'll Get

After running the script, you'll see:
```
Your SSH Connection Details:
============================
IP Address: 192.168.1.100
Username:   YourUsername

Connect from another PC using:
ssh YourUsername@192.168.1.100
```

**Save these details!** You'll need them from home.

---

## 🏠 From Your Home PC

### Edit Connection Scripts

Update these files with the details from above:
- `copy_files.ps1`
- `ssh_train.ps1`
- `download_model.ps1`

Change:
```powershell
$COLLEGE_USER = "YourUsername"      # From setup script
$COLLEGE_HOST = "192.168.1.100"     # From setup script
```

### Then Use:

```powershell
# 1. Copy files to college PC
.\copy_files.ps1

# 2. Start training remotely
.\ssh_train.ps1

# 3. After training, download model
.\download_model.ps1
```

---

## 🔄 If IP Address Changes

If the college PC gets a different IP address:

1. On college PC, run: `ipconfig`
2. Update the `$COLLEGE_HOST` in your scripts
3. Or re-run `setup_ssh_server.ps1` to get new info

---

## ✅ Verify Setup

Test from home PC:
```powershell
ssh YourUsername@192.168.1.100
```

If you get a password prompt, it works! 🎉

---

## 🆘 Troubleshooting

**Can't connect:**
- Make sure both PCs are on same network (or use VPN)
- Check Windows Firewall is allowing SSH (port 22)
- Verify SSH service is running: `Get-Service sshd`

**Connection refused:**
```powershell
# On college PC, restart SSH:
Restart-Service sshd
```

**Different network:**
- Option 1: Use college VPN
- Option 2: Use Remote Desktop instead (`mstsc`)
- Option 3: Ask IT for port forwarding

---

## 🎯 Auto-Start Verified

After running `setup_ssh_server.ps1`:
- SSH server starts when Windows boots ✅
- No need to manually start it ✅
- Works even after restart ✅

Just turn on the college PC and you can connect!
