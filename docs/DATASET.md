# Dataset Preparation Guide

## Overview

The PokéGlyph dataset consists of paired Pokémon images and ASCII art in pokescript style.

## Dataset Structure

```
data/
├── images/                      # Pokémon images
│   ├── 0001_bulbasaur.png
│   ├── 0001_bulbasaur_shiny.png
│   └── ...
├── ascii/                       # ASCII art
│   ├── 0001_bulbasaur.txt
│   ├── 0001_bulbasaur_shiny.txt
│   └── ...
├── pokemon_metadata.json        # Image metadata
├── ascii_dataset.json          # ASCII dataset index
├── dataset_train.jsonl         # Training data
├── dataset_val.jsonl           # Validation data
└── dataset_stats.json          # Dataset statistics
```

## Step-by-Step Guide

### 1. Download Pokémon Images

The first script downloads high-quality Pokémon images from PokeAPI:

```bash
python scripts/download_pokemon_images.py \
    --output data/images \
    --max 1025 \
    --batch-size 50
```

**Parameters:**
- `--output`: Directory to save images
- `--max`: Maximum Pokédex number (1025 = Gen 1-9)
- `--batch-size`: Number of concurrent downloads

**Output:**
- `data/images/`: PNG images with transparency
- `data/pokemon_metadata.json`: Metadata for all downloaded Pokémon

**Expected Time:** ~30-45 minutes  
**Storage:** ~2-3 GB

### 2. Generate ASCII Art

This requires `pokemon-colorscripts` to be installed:

#### Installing pokemon-colorscripts

**Linux/macOS:**
```bash
git clone https://gitlab.com/phoneybadger/pokemon-colorscripts.git
cd pokemon-colorscripts
sudo ./install.sh
```

**Windows:**
Follow WSL installation or use pre-generated dataset.

#### Generate Dataset

```bash
python scripts/generate_ascii_dataset.py \
    --metadata data/pokemon_metadata.json \
    --output data/ascii
```

**Output:**
- `data/ascii/`: Text files with ANSI-colored ASCII art
- `data/ascii_dataset.json`: Index of ASCII files

**Expected Time:** ~1-2 hours  
**Storage:** ~50-100 MB

### 3. Create Training Dataset

Combine images and ASCII art into JSONL format:

```bash
python scripts/create_dataset.py \
    --input data/ascii_dataset.json \
    --output data/dataset.jsonl \
    --train-split 0.9 \
    --seed 42
```

**Parameters:**
- `--train-split`: Fraction for training (0.9 = 90% train, 10% val)
- `--seed`: Random seed for reproducibility

**Output:**
- `data/dataset_train.jsonl`: Training examples
- `data/dataset_val.jsonl`: Validation examples
- `data/dataset_stats.json`: Dataset statistics

## Dataset Format

### JSONL Entry

```json
{
  "pokemon_id": 25,
  "name": "pikachu",
  "image_path": "data/images/0025_pikachu.png",
  "ascii_art": "\033[38;2;255;255;0m█████...",
  "shiny": false
}
```

### Statistics

Typical dataset stats:
- **Total examples:** ~2000 (normal + shiny variants)
- **Train examples:** ~1800
- **Val examples:** ~200
- **Average ASCII length:** 400-600 characters
- **Shiny variants:** ~1000

## Data Augmentation

The dataset loader applies augmentation during training:

```python
# In src/data/dataset.py
class PokemonASCIIDataset:
    def __init__(self, ..., augment=True):
        # Color jitter
        # Random cropping
        # Brightness/contrast adjustment
```

## Dataset Validation

Verify dataset integrity:

```python
from src.data.dataset import PokemonASCIIDataset

# Load dataset
dataset = PokemonASCIIDataset("data/dataset_train.jsonl")

# Check sample
sample = dataset[0]
print(f"Pokémon: {sample['pokemon_name']}")
print(f"Image shape: {sample['image'].shape}")
print(f"ASCII length: {len(sample['ascii_text'])}")
```

## Using Pre-Generated Dataset

If you can't run pokemon-colorscripts, download pre-generated dataset:

```bash
# Download from release page
wget https://github.com/yourusername/pokeglyph/releases/download/v1.0.0/dataset.zip
unzip dataset.zip -d data/
```

## Custom Dataset

To add your own Pokémon or ASCII art:

1. Add image to `data/images/`
2. Create ASCII art file in `data/ascii/`
3. Add entry to `ascii_dataset.json`:

```json
{
  "pokemon_id": 9999,
  "name": "custom",
  "image_path": "data/images/custom.png",
  "ascii_path": "data/ascii/custom.txt",
  "shiny": false
}
```

4. Regenerate dataset:

```bash
python scripts/create_dataset.py --input data/ascii_dataset.json
```

## Dataset Quality Tips

1. **Image Quality:**
   - Use transparent PNG images
   - Prefer official artwork or home sprites
   - Remove backgrounds properly

2. **ASCII Quality:**
   - Use consistent pokescript style
   - Include ANSI 24-bit colors
   - Maintain proper spacing/padding

3. **Balance:**
   - Include variety of Pokémon types
   - Mix simple and complex designs
   - Include both normal and shiny variants

## Troubleshooting

### Missing Images
```bash
# Re-download missing Pokémon
python scripts/download_pokemon_images.py --start 100 --max 200
```

### Corrupt ASCII Files
```bash
# Regenerate specific Pokémon
pokemon-colorscripts -n pikachu > data/ascii/0025_pikachu.txt
```

### Dataset Too Large
```bash
# Use subset (e.g., Gen 1 only)
python scripts/create_dataset.py --input data/ascii_dataset.json --max-id 151
```

## Next Steps

After dataset preparation:
1. Verify dataset stats
2. Configure training parameters
3. Start training: `python src/train.py --config configs/train_config.yaml`
