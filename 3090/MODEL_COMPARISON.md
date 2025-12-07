# Model Comparison: Base vs Heavy (RTX 3090)

## Quick Comparison

| Metric | Base Model (4GB GPU) | Heavy Model (RTX 3090) |
|--------|---------------------|------------------------|
| **Vision Encoder** | ViT-Base (86M) | ViT-Large (307M) |
| **Text Decoder** | GPT-2 (124M) | GPT-2 Medium (355M) |
| **Total Parameters** | 210M | 662M (3.1x larger) |
| **Trainable Params** | 125M | 662M (all unfrozen) |
| **Model File Size** | ~500MB | ~1.3GB |
| **Batch Size** | 4 | 16 (+ grad accum 2) |
| **Training Time** | ~6 hours | ~4-5 hours |
| **Epochs** | 50 | 75 |
| **GPU Memory** | 3-4GB | 20-22GB |
| **ASCII Length** | 300 tokens | 512 tokens |

## Architecture Details

### Base Model (Home Computer)
```
ViT-Base-16 (224x224)
├── Hidden size: 768
├── Layers: 12
├── Attention heads: 12
└── Params: 86M

Projection Layer
├── Linear: 768 → 768
└── Params: 590K

GPT-2 Small
├── Hidden size: 768
├── Layers: 12
├── Attention heads: 12
└── Params: 124M

Total: ~210M parameters
```

### Heavy Model (RTX 3090)
```
ViT-Large-16 (224x224)
├── Hidden size: 1024
├── Layers: 24
├── Attention heads: 16
└── Params: 307M

Projection Layer
├── Linear: 1024 → 1024
├── LayerNorm: 1024
└── Params: 1.05M

GPT-2 Medium
├── Hidden size: 1024
├── Layers: 24
├── Attention heads: 16
└── Params: 355M

Total: ~662M parameters
```

## Performance Expectations

### Base Model
- ✅ Runs on 4GB VRAM
- ✅ Good quality ASCII art
- ✅ Fast inference
- ⚠️ Limited detail capacity
- ⚠️ Shorter ASCII sequences (300 tokens)

### Heavy Model
- ✅ Excellent quality ASCII art
- ✅ Better detail preservation
- ✅ Longer ASCII sequences (512 tokens)
- ✅ Better color accuracy
- ✅ More consistent generation
- ⚠️ Requires 24GB VRAM for training
- ⚠️ Slower inference (but still fast enough)

## Training Loss Comparison

### Expected Final Losses

**Base Model:**
- Train Loss: ~0.8 - 1.5
- Val Loss: ~1.0 - 2.0

**Heavy Model:**
- Train Loss: ~0.3 - 1.0 (significantly better)
- Val Loss: ~0.5 - 1.5 (better generalization)

## Why Heavy Model is Better

1. **More Capacity**: 662M vs 210M params = 3.1x more learning capacity
2. **Unfrozen Vision**: Full fine-tuning of ViT-Large captures Pokemon features better
3. **Longer Context**: 512 tokens allows more detailed ASCII art
4. **Better Architecture**: ViT-Large + GPT-2 Medium = state-of-the-art components
5. **More Training**: 75 epochs vs 50 epochs = more refinement

## Use Cases

### Use Base Model When:
- Training at home with limited GPU
- Need fast inference
- Storage space limited
- Quick prototyping

### Use Heavy Model When:
- Have access to RTX 3090 or better
- Want best possible quality
- Training for production use
- Want detailed ASCII art

## Memory Usage

### Base Model Training:
```
Model: ~1.5GB
Optimizer: ~1.0GB
Gradients: ~0.5GB
Activation: ~0.5GB
Total: ~3.5GB (fits in 4GB)
```

### Heavy Model Training:
```
Model: ~5.0GB
Optimizer: ~5.0GB
Gradients: ~5.0GB
Activation: ~3.0GB
Gradient Checkpointing: -2.0GB
Total: ~18-22GB (fits in 24GB)
```

## Generation Quality

### Base Model Output Example:
```
▒▒▒░░▒▒██▓▓██▒▒░░▒▒
░░▒▒██▓▓▓▓▓▓▓▓██▒▒░
▒▒██▓▓▓▓▓▓▓▓▓▓▓▓██▒
(Good, but simpler)
```

### Heavy Model Output Example:
```
▒▒▒░░░▒▒▒██████▓▓██▒▒░░▒▒▒
░░▒▒▒██▓▓▓▓▓▓▓▓▓▓▓▓▓▓██▒▒░
▒▒██▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓██
(More detailed, better colors)
```

## Recommendation

**For this project**: Use the Heavy Model on RTX 3090!

Why?
- ✅ You have access to 3090
- ✅ Better quality = better final result
- ✅ Only ~5 hours of training time
- ✅ Worth the extra time for quality

The base model is just a fallback for people without powerful GPUs.

---

**TL;DR**: Heavy model is 3x bigger, trains 3x better, generates higher quality ASCII art. Use it on the RTX 3090!
