# 🎯 QUICK START - RTX 3090 Training

## ⚠️ Prerequisites
- RTX 3090 (24GB VRAM)
- Python 3.8-3.11
- 10GB disk space
- Internet (for setup)

📖 Details: **PREREQUISITES.md**

---

## Copy This to College

```
PokéGlyph/
├── 3090/          ← All scripts here
├── src/           ← Source code
└── data/          ← Dataset files
```

## 🚀 SUPER EASY: One Command Setup!

**Windows:**
```bash
cd PokéGlyph/3090
setup.bat
```

**Linux/Mac:**
```bash
cd PokéGlyph/3090
chmod +x setup.sh
./setup.sh
```

✅ This installs dependencies AND runs checks automatically!

Then just:
```bash
run_training.bat    # Windows
./run_training.sh   # Linux/Mac
```

---

## OR: 3 Manual Steps

### 1️⃣ Install (5 minutes)
```bash
cd PokéGlyph/3090
pip install -r requirements.txt
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### 2️⃣ Check (30 seconds)
```bash
python check_setup.py
```
✅ Must pass ALL checks!

### 3️⃣ Train (4-5 hours)
```bash
# Windows:
run_training.bat

# Linux/Mac:
chmod +x run_training.sh
./run_training.sh
```

## Done! Copy Back
```
File: models/checkpoints/best_model_3090.pt (1.3GB)
```

---

## If Errors Occur

```bash
# See specific solution:
cat TROUBLESHOOTING.md

# Or check error prevention:
cat ERROR_PREVENTION.md
```

---

## Use tmux (Recommended)

```bash
# Start session
tmux new -s train

# Run training
./run_training.sh

# Detach (leave it running): Ctrl+B, then D
# Come back: tmux attach -t train
```

---

## Monitor Training

```bash
# Watch GPU:
watch -n 1 nvidia-smi

# Expected:
# - GPU Usage: 95-100%
# - VRAM: ~21-22 GB
# - Time: 3-4 min/epoch
```

---

## That's It! 🚀

Everything is automated and error-checked.
Just run the 3 commands above!
