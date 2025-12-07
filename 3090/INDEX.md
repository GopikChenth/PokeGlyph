# 📚 3090 Training Documentation Index

## 🚀 Start Here

**New to this?** → **[QUICK_START.md](QUICK_START.md)**
- 3-step process
- Takes 30 seconds to read
- Just copy and run!

---

## 📋 Step-by-Step Guides

### 1. **[PREREQUISITES.md](PREREQUISITES.md)** - Read First!
What you need before starting:
- Hardware requirements (RTX 3090, 16GB RAM, 10GB disk)
- Software requirements (Python 3.8-3.11, CUDA, drivers)
- Data requirements (dataset files)
- Network requirements (internet for setup)
- Common prerequisite issues and solutions

### 2. **[CHECKLIST.md](CHECKLIST.md)** - Follow Along
Step-by-step checklist:
- Prerequisites verification
- Files to copy
- Installation steps
- Training execution
- Bring model back home
- Time estimates

### 3. **[README.md](README.md)** - Complete Guide
Detailed instructions:
- What files to copy
- How to install dependencies
- How to run training
- What to expect during training
- What to bring back home
- Configuration details

---

## 🛠️ Tools & Scripts

### **setup.bat / setup.sh** - All-in-One Setup! ⭐
```bash
setup.bat       # Windows
./setup.sh      # Linux/Mac
```
Does everything:
- Checks Python version
- Installs all dependencies (~3-4GB)
- Runs pre-flight validation
- Prepares for training

### **install_dependencies.py** - Interactive Installer
```bash
python install_dependencies.py
```
Installs packages with progress feedback.

### **requirements.txt** - Package List
```bash
pip install -r requirements.txt
```
Simple pip install from file.

### **check_setup.py** - Pre-Flight Validation
```bash
python check_setup.py
```
Validates:
- Python version (3.8-3.11)
- All dependencies installed
- CUDA/GPU detected
- Dataset files exist
- Disk space sufficient
- Internet available

### **train_3090.py** - Main Training Script
```bash
python train_3090.py
```
Features:
- Automatic error handling
- Windows multiprocessing fix
- Gradient checkpointing enabled
- Progress tracking
- Clear error messages

### **run_training.bat** / **run_training.sh** - Auto-Run Scripts
```bash
run_training.bat  # Windows
./run_training.sh  # Linux/Mac
```
Does everything:
- Runs pre-flight check
- Starts training
- Shows success/failure
- Proper error codes

---

## 📖 Reference Documentation

### **[train_config_3090.yaml](train_config_3090.yaml)** - Configuration
Heavy model settings:
- ViT-Large (307M params)
- GPT-2 Medium (355M params)
- Batch size: 16
- 75 epochs
- Gradient checkpointing enabled

### **[MODEL_COMPARISON.md](MODEL_COMPARISON.md)** - Why Heavy Model?
Compares base vs heavy model:
- Architecture differences
- Performance expectations
- Training time comparison
- Quality improvements
- When to use which

---

## 🆘 Troubleshooting

### **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - When Things Go Wrong
Common errors and solutions:
- CUDA not available
- Out of memory
- DataLoader errors
- Slow training
- Loss is NaN
- Model won't load

### **[ERROR_PREVENTION.md](ERROR_PREVENTION.md)** - What's Been Fixed
Explains automatic fixes:
- Windows multiprocessing issue
- Gradient accumulation bug
- Missing gradient checkpointing
- Error handling added
- Pre-flight validation

---

## 📊 Quick Reference

### File Sizes
| File | Size | Purpose |
|------|------|---------|
| dataset_train.jsonl | ~13MB | Training data |
| dataset_val.jsonl | ~1.4MB | Validation data |
| images/ | ~2MB | Placeholder images |
| best_model_3090.pt | ~1.3GB | Trained model (bring back) |

### Time Estimates
| Task | Duration |
|------|----------|
| Copy files | ~5 min |
| Install dependencies | ~10 min |
| Pre-flight check | ~30 sec |
| Training (75 epochs) | ~4-5 hours |
| Copy model back | ~3 min |
| **Total** | **~5-6 hours** |

### Commands Cheatsheet
```bash
# Check everything
python check_setup.py

# Train (auto mode)
run_training.bat  # Windows
./run_training.sh  # Linux/Mac

# Train (manual)
python train_3090.py

# Monitor GPU
nvidia-smi
watch -n 1 nvidia-smi  # Linux/Mac

# Use tmux (recommended)
tmux new -s train
# Detach: Ctrl+B, then D
tmux attach -t train
```

---

## 🎯 Recommended Reading Order

### For First-Time Users:
1. **PREREQUISITES.md** - Verify you have everything
2. **QUICK_START.md** - Simple 3-step guide
3. **CHECKLIST.md** - Follow step-by-step
4. *(Optional)* TROUBLESHOOTING.md - Bookmark for later

### For Detailed Understanding:
1. **README.md** - Complete instructions
2. **MODEL_COMPARISON.md** - Why heavy model
3. **ERROR_PREVENTION.md** - What's automated
4. **train_config_3090.yaml** - Configuration details

### When Something Goes Wrong:
1. **TROUBLESHOOTING.md** - Look up your error
2. **ERROR_PREVENTION.md** - Check if already fixed
3. **check_setup.py** - Re-run validation
4. **PREREQUISITES.md** - Verify requirements

---

## 💡 Pro Tips

1. **Always run check_setup.py first** - Catches 90% of issues
2. **Use tmux/screen** - Can disconnect while training runs
3. **Monitor with nvidia-smi** - Ensure GPU is being used
4. **Start early** - Training takes 4-5 hours
5. **Keep documentation handy** - Bookmark this folder

---

## 📁 All Files in This Directory

```
3090/
├── INDEX.md                    ← You are here!
├── QUICK_START.md             ← Start here (one command!)
├── PREREQUISITES.md           ← Requirements
├── CHECKLIST.md               ← Step-by-step
├── README.md                  ← Full guide
├── MODEL_COMPARISON.md        ← Base vs Heavy
├── TROUBLESHOOTING.md         ← Fix errors
├── ERROR_PREVENTION.md        ← What's fixed
│
├── setup.bat                  ← ⭐ All-in-one setup (Windows)
├── setup.sh                   ← ⭐ All-in-one setup (Linux/Mac)
├── requirements.txt           ← ⭐ Package list for pip
├── install_dependencies.py    ← ⭐ Interactive installer
│
├── train_3090.py              ← Training script
├── train_config_3090.yaml     ← Configuration
├── check_setup.py             ← Validation script
├── run_training.bat           ← Auto-run (Windows)
└── run_training.sh            ← Auto-run (Linux/Mac)
```

---

## ✅ Success Criteria

You're ready when:
- ✅ Ran `check_setup.py` - All checks passed
- ✅ Have RTX 3090 access
- ✅ Dataset files copied
- ✅ Read QUICK_START.md
- ✅ 5-6 hours available

Then just run: `run_training.bat` or `./run_training.sh`

---

## 🎉 After Training

You'll have:
- `models/checkpoints/best_model_3090.pt` (~1.3GB)
- Much better quality than base model
- Ready to use at home with `pokegen` CLI

Copy that one file back home and you're done! 🚀

---

**Questions?** Check the specific document above for detailed info!
