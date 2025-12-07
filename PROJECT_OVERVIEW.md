# PokéGlyph Project Overview

## 📁 Complete Project Structure

```
pokeglyph/
├── src/                          # Source code
│   ├── __init__.py              # Package initialization
│   ├── train.py                 # Training script
│   │
│   ├── model/                   # Model architecture
│   │   ├── __init__.py
│   │   └── pokegen_model.py    # Vision-to-ASCII model
│   │
│   ├── data/                    # Data loading
│   │   ├── __init__.py
│   │   └── dataset.py          # PyTorch dataset
│   │
│   ├── inference/               # Inference engine
│   │   ├── __init__.py
│   │   └── generator.py        # ASCII generator
│   │
│   ├── cli/                     # Command-line interface
│   │   └── pokegen.py          # CLI tool
│   │
│   └── utils/                   # Utilities
│       ├── __init__.py
│       ├── pokeapi.py          # PokeAPI client
│       ├── image_utils.py      # Image preprocessing
│       └── ansi_utils.py       # ANSI color utilities
│
├── scripts/                      # Dataset generation
│   ├── download_pokemon_images.py
│   ├── generate_ascii_dataset.py
│   └── create_dataset.py
│
├── configs/                      # Configuration files
│   ├── train_config.yaml       # 4GB VRAM config
│   └── train_config_high_vram.yaml
│
├── data/                         # Dataset (generated)
│   ├── images/                 # Pokémon images
│   ├── ascii/                  # ASCII art
│   ├── pokemon_metadata.json
│   ├── dataset_train.jsonl
│   └── dataset_val.jsonl
│
├── models/                       # Model checkpoints
│   └── checkpoints/
│       └── best_model.pt
│
├── docs/                         # Documentation
│   └── DATASET.md
│
├── examples/                     # Usage examples
│   ├── pokemon_list.txt
│   └── usage_examples.py
│
├── requirements.txt             # Python dependencies
├── setup.py                     # Package setup
├── test_setup.py               # Installation test
├── README.md                    # Main documentation
├── QUICKSTART.md               # Quick start guide
├── LICENSE                      # MIT license
└── .gitignore                  # Git ignore rules
```

## 🔄 Complete Workflow

### Phase 1: Setup (5-10 minutes)

```bash
# 1. Clone and install
git clone <repository>
cd pokeglyph
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Test installation
python test_setup.py
```

### Phase 2: Dataset Generation (2-3 hours)

```bash
# 1. Download Pokémon images (~30 min)
python scripts/download_pokemon_images.py

# 2. Generate ASCII art (~1-2 hours)
# Requires pokemon-colorscripts to be installed
python scripts/generate_ascii_dataset.py

# 3. Create training dataset (~1 min)
python scripts/create_dataset.py
```

### Phase 3: Training (4-6 hours)

```bash
# For 4GB VRAM GPU
python src/train.py --config configs/train_config.yaml

# For 6GB+ VRAM GPU (better results)
python src/train.py --config configs/train_config_high_vram.yaml

# Resume training
python src/train.py --config configs/train_config.yaml --resume models/checkpoints/checkpoint_epoch_10.pt
```

### Phase 4: Inference (Instant)

```bash
# Generate by name
pokegen pikachu

# Generate shiny variant
pokegen charizard --shiny

# Generate from image
pokegen --img custom_pokemon.png -o output.txt

# Batch generation
pokegen batch examples/pokemon_list.txt -o output/
```

## 🧠 Model Details

### Architecture

**Vision Encoder (ViT)**
- Model: `google/vit-base-patch16-224-in21k`
- Parameters: ~86M
- Input: 224×224 RGB images
- Output: 768-dim embeddings
- Status: Frozen (for VRAM efficiency)

**Projection Layer**
- Input: 768-dim (ViT output)
- Hidden: 768-dim
- Output: 768-dim (GPT-2 space)
- Layers: Linear → LayerNorm → GELU → Dropout → Linear
- Trainable: Yes

**Text Decoder (GPT-2)**
- Model: `gpt2` (124M params) or `distilgpt2` (82M params)
- Context: Vision embedding + text tokens
- Output: ASCII art tokens
- Trainable: Yes

### Training Strategy

**Memory Optimization:**
- FP16 mixed precision: Reduces VRAM by ~50%
- Gradient checkpointing: Trades compute for memory
- Frozen vision encoder: Saves ~40% VRAM
- Gradient accumulation: Simulates large batch size

**Hyperparameters (4GB VRAM):**
- Batch size: 4
- Gradient accumulation: 4
- Effective batch size: 16
- Learning rate: 5e-5
- Max epochs: 50
- Expected VRAM: ~3.2 GB

**Hyperparameters (6GB+ VRAM):**
- Batch size: 8
- Gradient accumulation: 2
- Effective batch size: 16
- Learning rate: 3e-5
- Vision encoder: Fine-tuned
- Expected VRAM: ~5.5 GB

## 📊 Expected Results

### Dataset Stats
- Total Pokémon: ~1025 (Gen 1-9)
- Training examples: ~1800
- Validation examples: ~200
- ASCII length: 400-600 chars
- Colors: 24-bit RGB

### Training Metrics
- Initial loss: ~8-10
- Final loss: ~2-3
- Val loss: ~2.5-3.5
- Training time: 4-6 hours (RTX 3050)
- Convergence: ~30-40 epochs

### Generation Quality
- Accurate shapes: ✅
- Color matching: ✅
- Grid alignment: ✅
- Unicode blocks: ✅
- Terminal compatible: ✅

## 🔧 Customization

### Use Different Models

```yaml
# configs/train_config.yaml
model:
  vision_encoder: "google/vit-small-patch16-224"  # Smaller
  text_decoder: "distilgpt2"  # Faster, less VRAM
```

### Adjust Generation

```python
generator.generate_from_name(
    "pikachu",
    temperature=0.7,   # 0.5-0.9 recommended
    top_p=0.9,        # Nucleus sampling
    num_beams=1,      # 1-3 for quality
    max_length=1024   # Max output length
)
```

### Custom Dataset

1. Add images to `data/images/`
2. Generate ASCII with pokemon-colorscripts
3. Update `ascii_dataset.json`
4. Regenerate training data

## 🎯 Use Cases

1. **Terminal Decoration**
   - Login splash screens
   - Shell prompts
   - Terminal art galleries

2. **Game Development**
   - ASCII roguelikes
   - Text-based games
   - Retro game assets

3. **Art Generation**
   - Pixel art → ASCII conversion
   - Style transfer experiments
   - Creative coding projects

4. **Education**
   - ML/AI learning project
   - Vision-language models
   - PyTorch training example

## 🚀 Performance Optimization

### Faster Training
```yaml
training:
  num_workers: 8          # More data loading threads
  gradient_checkpointing: false  # Faster but more VRAM
  mixed_precision: "bf16"  # Better precision (Ampere+)
```

### Faster Inference
```python
# Use smaller model
generator = create_generator("model.pt", device="cuda")

# Disable sampling
generator.generate_from_name("pikachu", do_sample=False, temperature=0)

# Reduce max length
generator.generate_from_name("pikachu", max_length=512)
```

## 📈 Monitoring

### Training Progress
```bash
# Terminal output shows:
# - Training loss per batch
# - Validation loss per epoch
# - Learning rate
# - ETA

# Enable Weights & Biases:
# Set use_wandb: true in config
# Run: wandb login
```

### Model Checkpoints
```
models/checkpoints/
├── checkpoint_epoch_1.pt
├── checkpoint_epoch_5.pt
├── ...
└── best_model.pt  # Best validation loss
```

## 🐛 Common Issues

### Out of Memory
**Solution:** Reduce batch size, increase gradient accumulation

### Slow Training
**Solution:** Increase num_workers, use SSD, enable AMP

### Poor Quality
**Solution:** Train longer, adjust temperature, use beam search

### Import Errors
**Solution:** Run `pip install -r requirements.txt` again

## 📚 Further Reading

- [PyTorch Documentation](https://pytorch.org/docs/)
- [Hugging Face Transformers](https://huggingface.co/docs/transformers)
- [Vision Transformers Paper](https://arxiv.org/abs/2010.11929)
- [GPT-2 Paper](https://d4mucfpksywv.cloudfront.net/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

## 📄 License

MIT License - See LICENSE file

## 🙏 Credits

- **pokemon-colorscripts**: ASCII art reference
- **PokeAPI**: Pokémon data source
- **Hugging Face**: Pretrained models
- **PyTorch**: Deep learning framework

---

**Built with ❤️ for the Pokémon and terminal art communities**
