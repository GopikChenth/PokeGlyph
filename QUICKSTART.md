# PokéGlyph Quick Start Guide

## 📋 Prerequisites

- Python 3.8+
- CUDA-capable GPU (4GB+ VRAM)
- pokemon-colorscripts (for dataset generation)

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/pokeglyph.git
cd pokeglyph

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install pokemon-colorscripts (for dataset generation)
# Follow instructions at: https://gitlab.com/phoneybadger/pokemon-colorscripts
```

## 📊 Dataset Generation

### Step 1: Download Pokémon Images

```bash
python scripts/download_pokemon_images.py --output data/images --max 1025
```

This downloads all Pokémon from Gen 1-9 (~2GB).

### Step 2: Generate ASCII Art

```bash
python scripts/generate_ascii_dataset.py --metadata data/pokemon_metadata.json --output data/ascii
```

This creates ASCII art using pokemon-colorscripts.

### Step 3: Create Training Dataset

```bash
python scripts/create_dataset.py --input data/ascii_dataset.json --output data/dataset.jsonl --train-split 0.9
```

This creates `dataset_train.jsonl` and `dataset_val.jsonl`.

## 🧮 Training

### For 4GB VRAM GPUs (GTX 1650, RTX 3050)

```bash
python src/train.py --config configs/train_config.yaml
```

**Expected VRAM usage:** ~3.2 GB

### For 6GB+ VRAM GPUs

```bash
python src/train.py --config configs/train_config_high_vram.yaml
```

**Expected VRAM usage:** ~5.5 GB

### Resume Training

```bash
python src/train.py --config configs/train_config.yaml --resume models/checkpoints/checkpoint_epoch_10.pt
```

## 🎨 Inference

### Using Python

```python
from src.inference.generator import create_generator

# Load model
generator = create_generator("models/checkpoints/best_model.pt")

# Generate from Pokémon name
ascii_art = generator.generate_from_name("pikachu")
print(ascii_art)

# Generate shiny variant
ascii_art = generator.generate_from_name("charizard", shiny=True)
print(ascii_art)

# Generate from image
ascii_art = generator.generate_from_image("path/to/pokemon.png")
print(ascii_art)
```

### Using CLI

```bash
# Generate by name
pokegen pikachu

# Generate shiny
pokegen eevee --shiny

# Generate from image
pokegen --img my_pokemon.png

# Save to file
pokegen mewtwo -o mewtwo.txt

# Batch generation
pokegen batch pokemon_list.txt -o output/
```

## 📝 Configuration

Edit `configs/train_config.yaml` to customize training:

```yaml
model:
  vision_encoder: "google/vit-base-patch16-224-in21k"
  text_decoder: "gpt2"  # or "distilgpt2" for smaller model
  freeze_vision: true  # false to fine-tune vision encoder

training:
  batch_size: 4  # Increase for more VRAM
  gradient_accumulation: 4
  learning_rate: 5.0e-5
  max_epochs: 50
  mixed_precision: "fp16"  # or "bf16" for better precision
```

## 🔧 Troubleshooting

### Out of Memory (OOM) Errors

1. Reduce `batch_size` in config
2. Increase `gradient_accumulation`
3. Enable `freeze_vision: true`
4. Use `distilgpt2` instead of `gpt2`

### Slow Training

1. Increase `num_workers` in config
2. Use SSD for dataset storage
3. Enable `mixed_precision: "fp16"`

### Poor Generation Quality

1. Train for more epochs
2. Increase dataset size
3. Adjust `temperature` and `top_p` parameters
4. Use beam search: `num_beams: 3`

## 📊 Monitoring Training

### Using Weights & Biases

```yaml
# In train_config.yaml
training:
  use_wandb: true
  wandb_project: "pokeglyph"
  wandb_entity: "your-username"
```

Then login:
```bash
wandb login
```

### Manual Monitoring

Check training logs in terminal and validation loss in checkpoints.

## 🎯 Tips for Best Results

1. **Dataset Quality**: Ensure pokemon-colorscripts is properly installed
2. **Training Time**: Expect ~4-6 hours on RTX 3050 for 50 epochs
3. **Generation Parameters**: 
   - Lower `temperature` (0.5-0.7) for more consistent output
   - Higher `temperature` (0.8-1.0) for more creative output
   - Use `num_beams > 1` for better quality (slower)
4. **Model Selection**:
   - `gpt2` (124M): Better quality, more VRAM
   - `distilgpt2` (82M): Faster, less VRAM

## 📚 Additional Resources

- [Full Documentation](docs/)
- [Model Architecture](docs/architecture.md)
- [Training Guide](docs/training.md)
- [API Reference](docs/api.md)

## 🆘 Getting Help

1. Check [Issues](https://github.com/yourusername/pokeglyph/issues)
2. Read [FAQ](docs/faq.md)
3. Open a new issue with:
   - System specs (GPU, VRAM, OS)
   - Full error message
   - Config file used
