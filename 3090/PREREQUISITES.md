# Prerequisites for RTX 3090 Training

## 🖥️ Hardware Requirements

### Minimum (What You Need)
- **GPU**: NVIDIA RTX 3090 (24GB VRAM) or equivalent
  - Alternatives: RTX 4090, A6000, A100
  - **NOT compatible**: RTX 3060/3070/3080, GTX series (insufficient VRAM)
- **RAM**: 16GB system RAM minimum (32GB recommended)
- **Storage**: 10GB free space
  - Dataset: ~15MB
  - Models during training: ~2-3GB
  - Final model: ~1.3GB
- **CPU**: Any modern multi-core CPU (for data loading)

### For Home Computer (Inference Only)
- **GPU**: Not required (can use CPU, just slower)
- **RAM**: 8GB minimum
- **Storage**: 2GB for final model

---

## 💿 Software Requirements

### Operating System
- ✅ **Linux** (Ubuntu 20.04+ recommended)
- ✅ **Windows** 10/11 with WSL2 or native
- ✅ **macOS** (with Apple Silicon, though no CUDA)

### Python
- **Version**: Python 3.8 - 3.11
- ⚠️ **Not Python 3.12+** (some dependencies may have issues)
- Check: `python --version` or `python3 --version`

### CUDA & Drivers

#### For NVIDIA GPU:
1. **NVIDIA Drivers**
   - Version: 525.x or newer
   - Download: [nvidia.com/drivers](https://www.nvidia.com/drivers)
   - Check: `nvidia-smi` in terminal

2. **CUDA Toolkit** (usually comes with PyTorch)
   - Version: CUDA 11.8 or 12.1
   - PyTorch will install compatible version
   - Check: `nvcc --version` (optional, not required if using PyTorch's CUDA)

---

## 📦 Python Dependencies

### Required Packages (Auto-installed)
```bash
pip install torch torchvision transformers pillow pyyaml tqdm opencv-python-headless
```

### What Each Does:
- **torch**: PyTorch deep learning framework (~2GB)
- **torchvision**: Image processing for PyTorch (~500MB)
- **transformers**: Hugging Face models (ViT, GPT-2) (~500MB)
- **pillow**: Image loading and manipulation (~10MB)
- **pyyaml**: Configuration file parsing (~1MB)
- **tqdm**: Progress bars (~100KB)
- **opencv-python-headless**: Image processing (~50MB)

### Installation Notes:

**For CUDA-enabled PyTorch (GPU):**
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

**For CPU-only PyTorch (fallback):**
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

**Other dependencies:**
```bash
pip install transformers pillow pyyaml tqdm opencv-python-headless
```

---

## 📁 Data Requirements

### Before Going to College

You must have these files prepared:

```
PokéGlyph/data/
├── dataset_train.jsonl    ← 1,616 samples (~13MB)
├── dataset_val.jsonl      ← 180 samples (~1.4MB)
└── images/                ← Pokemon images (1,796 files)
```

### How to Get the Data

**Already done!** If you followed the setup, you have:
- ✅ Cloned pokescript repository
- ✅ Ran `python scripts/convert_pokescript_data.py`
- ✅ Ran `python scripts/create_minimal_dataset.py`

**To verify:**
```bash
# Check files exist
ls data/dataset_train.jsonl
ls data/dataset_val.jsonl
ls data/images/

# Check sample counts
python -c "import json; print(len([json.loads(line) for line in open('data/dataset_train.jsonl')]))"
# Should output: 1616
```

---

## 🌐 Network Requirements

### Initial Setup (One-Time)
- **Internet required** for:
  - Installing Python packages (~3GB download)
  - Downloading pre-trained models (first run only):
    - ViT-Large: ~1.2GB
    - GPT-2 Medium: ~1.5GB
  - Total: ~5-6GB first-time download

### During Training
- **No internet needed** - All models cached locally
- Can disconnect after initial model download

### At College
- Check if college network:
  - Allows large downloads (for first-time setup)
  - Allows pip/PyPI access
  - Allows Hugging Face hub access
  - Has any proxy requirements

---

## ⚙️ System Configuration

### Linux/Mac Recommendations
```bash
# Increase file descriptor limit (for data loading)
ulimit -n 4096

# Use multiple CPU cores
export OMP_NUM_THREADS=8
```

### Windows Recommendations
```powershell
# No special config needed
# Script auto-disables multiprocessing
```

---

## 🔍 Pre-Installation Checks

### Check Python Version
```bash
python --version
# or
python3 --version
```
Expected: `Python 3.8.x`, `3.9.x`, `3.10.x`, or `3.11.x`

### Check pip
```bash
pip --version
# or
pip3 --version
```

### Check NVIDIA GPU (College Computer)
```bash
nvidia-smi
```
Should show RTX 3090 with ~24GB memory

### Check Disk Space
```bash
# Linux/Mac
df -h .

# Windows
Get-PSDrive
```
Need: 10GB free minimum

---

## 📋 Pre-Flight Checklist

Run this **before going to college**:

- [ ] Python 3.8-3.11 installed
- [ ] pip/pip3 working
- [ ] Data files exist (`dataset_train.jsonl`, `dataset_val.jsonl`)
- [ ] Data has 1,616 + 180 samples
- [ ] All folders ready to copy: `3090/`, `src/`, `data/`
- [ ] USB drive or cloud storage ready (need ~50MB for code + 15MB for data)

Run this **at college** (automated):

- [ ] `python check_setup.py` - Validates everything!

---

## 🚨 Common Prerequisites Issues

### "Python not found"
**Solution**: Install Python from [python.org](https://python.org)

### "pip not found"
**Solution**:
```bash
# Linux/Mac
sudo apt install python3-pip  # Ubuntu/Debian
brew install python           # macOS

# Windows
python -m ensurepip --upgrade
```

### "CUDA not available"
**Solution**: Install NVIDIA drivers, then reinstall PyTorch:
```bash
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### "Permission denied" (Linux/Mac)
**Solution**: Use `--user` flag:
```bash
pip install --user torch torchvision transformers pillow pyyaml tqdm opencv-python-headless
```

### "Disk space full"
**Solution**: Need 10GB free. Clean up space or use different drive.

---

## 💾 Installation Size Summary

| Component | Size | Required |
|-----------|------|----------|
| Python packages | ~3-4GB | ✅ Yes |
| Pre-trained models | ~2.7GB | ✅ Yes (auto-downloaded) |
| Dataset | ~15MB | ✅ Yes |
| Source code | ~1MB | ✅ Yes |
| Training checkpoints | ~1-3GB | Created during training |
| **Total** | **~10GB** | |

---

## ✅ Ready to Go?

If you have:
- ✅ RTX 3090 (or equivalent 24GB VRAM GPU)
- ✅ Python 3.8-3.11
- ✅ 10GB disk space
- ✅ Internet connection (for initial setup)
- ✅ Dataset files prepared

**You're ready!** Follow the steps in:
- **QUICK_START.md** for simple 3-step guide
- **README.md** for detailed instructions
- **CHECKLIST.md** for step-by-step checklist
