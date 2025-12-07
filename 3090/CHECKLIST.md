 # Quick Setup Checklist for RTX 3090 Training

## Prerequisites Check

- [ ] Have access to RTX 3090 (or 24GB VRAM GPU)
- [ ] Python 3.8-3.11 installed (not 3.12+)
- [ ] 10GB free disk space available
- [ ] Internet connection available (for pip installs)

👉 **See PREREQUISITES.md for details**

---

## Before You Go to College

- [ ] Verify dataset files exist:
  - [ ] `data/dataset_train.jsonl` (1,616 samples)
  - [ ] `data/dataset_val.jsonl` (180 samples)
  - [ ] `data/images/` folder with Pokemon images

- [ ] Copy to USB drive or cloud:
  - [ ] Entire `PokéGlyph/` folder, OR
  - [ ] Just: `3090/`, `src/`, `data/` folders

## At College Computer (with RTX 3090)

- [ ] Copy files to college computer
- [ ] Open terminal in `PokéGlyph/3090/` folder

### Option A: Auto-Install (Recommended)
- [ ] Run setup script:
  ```bash
  setup.bat          # Windows
  ./setup.sh         # Linux/Mac
  ```
  This installs everything and checks setup!

### Option B: Manual Install
- [ ] Install dependencies:
  ```bash
  pip install -r requirements.txt
  pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
  ```
- [ ] Check GPU is detected:
  ```bash
  python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0))"
  ```
- [ ] Start training:
  ```bash
  python train_3090.py
  ```
- [ ] Wait 4-5 hours (heavy model with 662M params!)
- [ ] Copy back: `models/checkpoints/best_model_3090.pt` (~1.3GB)

## Back at Home

- [ ] Place `best_model_3090.pt` in `models/checkpoints/`
- [ ] Test generation:
  ```bash
  pokegen pikachu
  ```

## Time Estimates

- Dataset copy: ~5 minutes
- Dependency install: ~10 minutes
- Training: ~4-5 hours (for 75 epochs with heavy model)
- Model copy back: ~3 minutes (~1.3GB file)

**Total time needed at college: ~5-6 hours**

---

💡 **Pro Tip**: Use `tmux` or `screen` so you can start training and disconnect/leave while it runs!

```bash
# Start tmux session
tmux new -s training

# Run training
python train_3090.py

# Detach: Press Ctrl+B, then D
# Reattach later: tmux attach -t training
```
