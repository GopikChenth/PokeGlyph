# SSH Remote Training - Quick Reference

## 🚀 3 Simple Steps

### 1. Edit Connection Details

Open these files and edit the variables at the top:
- `ssh_train.sh` or `ssh_train.ps1` (Windows)
- `copy_files.sh` or `copy_files.ps1` (Windows)
- `download_model.sh` or `download_model.ps1` (Windows)

Change:
```bash
COLLEGE_USER="your_username"     # Your college login
COLLEGE_HOST="192.168.1.100"     # College PC IP address
```

### 2. Copy Files to College PC

**Linux/Mac:**
```bash
chmod +x copy_files.sh
./copy_files.sh
```

**Windows PowerShell:**
```powershell
.\copy_files.ps1
```

### 3. Start Training

**Linux/Mac:**
```bash
chmod +x ssh_train.sh
./ssh_train.sh
```

**Windows PowerShell:**
```powershell
.\ssh_train.ps1
```

---

## 📥 After Training: Download Model

**Linux/Mac:**
```bash
chmod +x download_model.sh
./download_model.sh
```

**Windows PowerShell:**
```powershell
.\download_model.ps1
```

---

## 🔑 How to Find Your College PC's IP

On the college computer, run:
```bash
hostname -I
# or
ip addr show
```

---

## 📖 Full Guide

See **SSH_GUIDE.md** for complete instructions, troubleshooting, and advanced usage.

---

## 📁 Files in This Folder

```
ssh/
├── README.md              ← You are here!
├── SSH_GUIDE.md           ← Complete guide
│
├── ssh_train.sh           ← Start training (Linux/Mac)
├── ssh_train.ps1          ← Start training (Windows)
│
├── ssh_connect.sh         ← Simple SSH connection
│
├── copy_files.sh          ← Copy to college PC (Linux/Mac)
├── copy_files.ps1         ← Copy to college PC (Windows)
│
├── download_model.sh      ← Get trained model (Linux/Mac)
└── download_model.ps1     ← Get trained model (Windows)
```

---

## ⚠️ First Time Setup

Make scripts executable (Linux/Mac only):
```bash
chmod +x *.sh
```

---

## 💡 Pro Tip

Use **tmux** so you can disconnect and training continues:

```bash
ssh user@college-pc
tmux new -s train
cd ~/PokéGlyph/3090
./run_training.sh

# Press Ctrl+B, then D to detach
# You can now close SSH!

# Reconnect later:
ssh user@college-pc
tmux attach -s train
```
