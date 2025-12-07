# SSH Remote Training Guide

## 🌐 Training on College PC via SSH

This guide helps you train the model on your college's RTX 3090 computer **from home** using SSH.

---

## 📋 Prerequisites

### On College Computer (Server):
- ✅ RTX 3090 with Ubuntu/Linux
- ✅ SSH server installed and running
- ✅ You have username/password or SSH key
- ✅ You know the IP address or hostname

### On Your Home Computer (Client):
- ✅ SSH client (built into Windows 10+, Mac, Linux)
- ✅ Internet connection
- ✅ College network access (VPN if needed)

---

## 🔧 Setup on College Computer (One-Time)

### 1. Enable SSH on College PC

**If not already enabled:**
```bash
# On the college computer
sudo apt update
sudo apt install openssh-server
sudo systemctl start ssh
sudo systemctl enable ssh
```

### 2. Get the IP Address
```bash
# On the college computer
ip addr show
# or
hostname -I
```
Note the IP address (e.g., `192.168.1.100`)

### 3. Test SSH Access
```bash
# From your home computer
ssh username@192.168.1.100
# Replace username with your college login
# Replace IP with actual IP from step 2
```

---

## 📤 Copy Files to College Computer

### Option 1: Using SCP (Secure Copy)

**From your home computer:**
```bash
# Copy entire PokéGlyph folder
scp -r "S:\Web Projects\PokéGlyph" username@192.168.1.100:~/

# Or copy only needed folders
scp -r "S:\Web Projects\PokéGlyph\3090" username@192.168.1.100:~/PokéGlyph/
scp -r "S:\Web Projects\PokéGlyph\src" username@192.168.1.100:~/PokéGlyph/
scp -r "S:\Web Projects\PokéGlyph\data" username@192.168.1.100:~/PokéGlyph/
```

### Option 2: Using SFTP (if SCP not available)

```bash
# Start SFTP session
sftp username@192.168.1.100

# In SFTP prompt:
put -r "S:\Web Projects\PokéGlyph"
# or
lcd "S:\Web Projects\PokéGlyph"
cd ~
mkdir PokéGlyph
cd PokéGlyph
put -r 3090
put -r src
put -r data
bye
```

### Option 3: Using Git (Recommended if you have GitHub)

**On college computer:**
```bash
cd ~
git clone https://github.com/yourusername/pokeglyph.git
cd pokeglyph
```

---

## 🚀 Start Training via SSH

### Method 1: Simple SSH Session

```bash
# Connect
ssh username@192.168.1.100

# Once connected:
cd ~/PokéGlyph/3090
./setup.sh
./run_training.sh
```

⚠️ **Problem**: Connection lost = training stops!

---

### Method 2: Using tmux (Recommended) ⭐

**tmux lets you disconnect and training continues!**

```bash
# Connect via SSH
ssh username@192.168.1.100

# Start tmux session
tmux new -s pokeglyph

# Run training
cd ~/PokéGlyph/3090
./setup.sh
./run_training.sh

# Detach from tmux: Press Ctrl+B, then D
# You can now close SSH and training continues!

# Later, reconnect:
ssh username@192.168.1.100
tmux attach -s pokeglyph
```

**tmux Commands:**
- Create session: `tmux new -s pokeglyph`
- Detach: `Ctrl+B`, then press `D`
- Reattach: `tmux attach -s pokeglyph`
- List sessions: `tmux ls`
- Kill session: `tmux kill-session -t pokeglyph`

---

### Method 3: Using screen (Alternative to tmux)

```bash
# Connect via SSH
ssh username@192.168.1.100

# Start screen session
screen -S pokeglyph

# Run training
cd ~/PokéGlyph/3090
./run_training.sh

# Detach: Press Ctrl+A, then D

# Reattach later:
ssh username@192.168.1.100
screen -r pokeglyph
```

---

### Method 4: Using nohup (No hangup)

```bash
# Connect via SSH
ssh username@192.168.1.100

# Run with nohup (continues after disconnect)
cd ~/PokéGlyph/3090
nohup python train_3090.py > training.log 2>&1 &

# Check progress:
tail -f training.log

# Find process:
ps aux | grep train_3090
```

---

## 📊 Monitor Training Progress

### View Live Progress
```bash
# Connect to college PC
ssh username@192.168.1.100

# If using tmux:
tmux attach -s pokeglyph

# Watch GPU usage:
watch -n 1 nvidia-smi

# Watch training log:
tail -f ~/PokéGlyph/3090/training.log
```

### Check from Home Without SSH
```bash
# Quick check (if tmux/screen running):
ssh username@192.168.1.100 "nvidia-smi"
ssh username@192.168.1.100 "tail -20 ~/PokéGlyph/3090/training.log"
```

---

## 📥 Copy Trained Model Back Home

### After Training Completes

**Option 1: SCP (from your home computer)**
```bash
scp username@192.168.1.100:~/PokéGlyph/models/checkpoints/best_model_3090.pt "S:\Web Projects\PokéGlyph\models\checkpoints\"
```

**Option 2: SFTP**
```bash
sftp username@192.168.1.100
get ~/PokéGlyph/models/checkpoints/best_model_3090.pt
bye
```

**Option 3: rsync (if available)**
```bash
rsync -avz --progress username@192.168.1.100:~/PokéGlyph/models/checkpoints/best_model_3090.pt "S:\Web Projects\PokéGlyph\models\checkpoints\"
```

---

## 🔐 SSH Key Setup (No Password Required)

### Generate SSH Key (One-Time)

**On your home computer:**
```bash
# Generate key pair
ssh-keygen -t ed25519 -C "your_email@example.com"
# Press Enter for default location
# Optional: Enter passphrase or leave blank

# Copy public key to college PC
ssh-copy-id username@192.168.1.100
```

Now you can SSH without password!

---

## 🛡️ Security Tips

1. **Use SSH keys** instead of passwords
2. **Change default SSH port** if possible:
   ```bash
   # On college PC: /etc/ssh/sshd_config
   Port 2222  # Instead of 22
   ```
3. **Enable firewall**:
   ```bash
   sudo ufw allow 22/tcp
   sudo ufw enable
   ```
4. **Disable root login**:
   ```bash
   # /etc/ssh/sshd_config
   PermitRootLogin no
   ```

---

## 🌐 Accessing via College Network

### If College Uses VPN

1. **Connect to college VPN first**
2. **Then SSH to internal IP**:
   ```bash
   # Example VPN workflow:
   sudo openvpn college-vpn.ovpn
   ssh username@192.168.x.x
   ```

### If College Has Public IP

```bash
# Use public IP or domain
ssh username@college.edu
# or
ssh username@123.45.67.89
```

### If Behind NAT/Firewall

**Ask IT department to:**
1. Set up port forwarding (SSH port 22 → college PC)
2. Provide public IP or domain name
3. Or use SSH tunneling/reverse tunnel

---

## 🚨 Troubleshooting

### "Connection refused"
- SSH server not running: `sudo systemctl start ssh`
- Wrong IP address: Check with `ip addr` on college PC
- Firewall blocking: `sudo ufw allow 22`

### "Permission denied"
- Wrong username or password
- SSH keys not set up correctly
- Check: `ls -la ~/.ssh/authorized_keys`

### "Connection timeout"
- Wrong IP address
- Network/VPN not connected
- Firewall blocking port

### Training stopped after disconnect
- Use tmux or screen!
- Or use nohup

### Can't copy files (too large)
- Use rsync with compression:
  ```bash
  rsync -avz --compress --progress file.pt user@host:path/
  ```

---

## 📝 Complete Workflow Example

```bash
# 1. Copy files to college PC (first time only)
scp -r "S:\Web Projects\PokéGlyph" username@college-pc:~/

# 2. Connect via SSH
ssh username@college-pc

# 3. Start tmux session
tmux new -s train

# 4. Setup and train
cd ~/PokéGlyph/3090
./setup.sh
./run_training.sh

# 5. Detach from tmux (Ctrl+B, then D)
# Close SSH, training continues!

# 6. Check progress later (reconnect)
ssh username@college-pc
tmux attach -s train

# 7. After completion, copy model back
exit  # Exit tmux and SSH
scp username@college-pc:~/PokéGlyph/models/checkpoints/best_model_3090.pt ./
```

---

## ⏱️ Time Estimates

| Task | Duration |
|------|----------|
| Initial file copy (65MB) | ~1-5 min |
| SSH connection | < 5 sec |
| Setup (first time) | ~10 min |
| Training (75 epochs) | ~4-5 hours |
| Copy model back (1.3GB) | ~2-10 min |

---

## 💡 Pro Tips

1. **Use tmux** - Absolutely essential for long-running tasks
2. **Test SSH first** - Make sure you can connect before copying files
3. **Keep terminal open** - Or use tmux to safely disconnect
4. **Monitor with watch** - `watch -n 1 nvidia-smi` shows live GPU usage
5. **Save training logs** - Easier to debug if something fails
6. **Use compression** - When copying large files over slow networks

---

## 🎯 Quick Commands Reference

```bash
# Connect
ssh user@host

# Copy files TO college PC
scp -r local/folder user@host:~/remote/path

# Copy files FROM college PC
scp user@host:~/remote/file.pt local/path

# Start persistent training
tmux new -s train
./run_training.sh
# Ctrl+B, then D to detach

# Reconnect
tmux attach -s train

# Monitor GPU
watch -n 1 nvidia-smi

# View logs
tail -f training.log
```

That's it! You can now train remotely on your college's RTX 3090! 🚀
