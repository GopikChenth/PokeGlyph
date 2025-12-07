# Common Errors & Solutions

## Before Running (Run `python check_setup.py` first!)

### ✗ CUDA not available
**Error**: "CUDA not available" or "GPU: None"

**Solutions**:
1. Install NVIDIA drivers: [nvidia.com/drivers](https://www.nvidia.com/drivers)
2. Install CUDA-enabled PyTorch:
   ```bash
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```
3. Verify with: `python -c "import torch; print(torch.cuda.is_available())"`

---

### ✗ Dependencies not installed
**Error**: "ModuleNotFoundError: No module named 'X'"

**Solution**:
```bash
pip install torch torchvision transformers pillow pyyaml tqdm opencv-python-headless
```

---

### ✗ Data files not found
**Error**: "dataset_train.jsonl not found"

**Solution**: Copy the `data/` folder from your home computer!
```
PokéGlyph/data/
├── dataset_train.jsonl
├── dataset_val.jsonl
└── images/
```

---

## During Training

### ⚠ Out of memory
**Error**: "RuntimeError: CUDA out of memory"

**Solutions**:
1. Reduce batch size in `train_config_3090.yaml`:
   ```yaml
   batch_size: 8  # Try 8 instead of 16
   ```

2. Enable gradient checkpointing (already enabled by default)

3. Close other GPU programs (Chrome, games, etc.)

---

### ⚠ Training very slow
**Symptoms**: < 1 it/s (should be ~5-10 it/s)

**Solutions**:
1. Check GPU usage: `nvidia-smi`
2. If GPU usage is low, reduce `num_workers`:
   ```yaml
   num_workers: 0  # Or 2-4
   ```
3. Close background programs

---

### ⚠ IndexError: index out of range
**Error**: "IndexError: index out of range in self"

**Solution**: ASCII sequences too long. Reduce in config:
```yaml
max_ascii_length: 256  # Try lower value
```

---

### ⚠ Multiprocessing error (Windows only)
**Error**: "RuntimeError: DataLoader worker exited"

**Solution**: Already fixed! Script auto-sets `num_workers=0` on Windows.

If still happens, manually set in `train_config_3090.yaml`:
```yaml
num_workers: 0
```

---

### ⚠ Loss is NaN
**Symptoms**: Loss shows "nan" after a few batches

**Solutions**:
1. Lower learning rate:
   ```yaml
   learning_rate: 1.0e-5  # Try lower
   ```

2. Check for corrupted data:
   ```bash
   python -c "import json; [json.loads(line) for line in open('../data/dataset_train.jsonl')]"
   ```

---

## After Training

### ⚠ Model file not found
**Error**: "best_model_3090.pt not found"

**Solutions**:
1. Check `models/checkpoints/` directory
2. Training might have failed - check terminal output
3. Use any checkpoint: `checkpoint_epoch_10.pt`, etc.

---

### ⚠ Model won't load at home
**Error**: "CUDA not available" when loading model at home

**Solution**: Load on CPU:
```python
checkpoint = torch.load('best_model_3090.pt', map_location='cpu')
```

---

## Quick Diagnostics

### Check GPU
```bash
nvidia-smi
```

### Check CUDA
```bash
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else None}')"
```

### Check Dataset
```bash
python -c "import json; data = [json.loads(line) for line in open('data/dataset_train.jsonl')]; print(f'Samples: {len(data)}')"
```

### Check Disk Space
```bash
df -h .  # Linux/Mac
```

```powershell
Get-PSDrive  # Windows
```

---

## Still Having Issues?

1. **Run pre-flight check**: `python check_setup.py`
2. **Check logs**: Look at terminal output for specific error
3. **Test small batch**: Edit config to `batch_size: 1` and `max_epochs: 1`
4. **Use base model**: If heavy model fails, use the base config (smaller)

---

## Contact Info

If errors persist:
1. Take screenshot of error
2. Note which step failed (setup, training epoch X, validation, etc.)
3. Check if it's a known issue in this guide
4. Try reducing model size (use gpt2 instead of gpt2-medium)
