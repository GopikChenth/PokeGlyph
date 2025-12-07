# PokéASCII-Gen — Vision-to-ASCII Pokémon Sprite Generator

<div align="center">

**Transform Pokémon images into beautiful terminal-ready ASCII art**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-red.svg)](https://pytorch.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

## 📘 Overview

PokéASCII-Gen is an AI-powered system that generates pokescript-style ASCII Pokémon sprites from either a Pokémon name or image. The model learns to mimic the exact visual style of the [pokemon-colorscripts](https://github.com/acxz/pokescript) project, producing terminal-compatible ANSI art.

### ✨ Features

- 🎨 **Vision-to-ASCII Generation**: Converts Pokémon images to ASCII art
- 🎯 **Name-based Generation**: Automatically fetches and converts Pokémon by name
- 🌈 **24-bit ANSI Colors**: Full RGB color support in terminals
- ✨ **Shiny Variants**: Generate shiny Pokémon sprites
- 💻 **Low VRAM**: Optimized for 4GB GPUs (GTX 1650, RTX 3050)
- 🚀 **Fast Inference**: Lightweight model for quick generation

## 🎯 Project Goal

Create a lightweight Vision-to-ASCII model that:
- Takes a Pokémon name OR image (without background)
- Produces high-quality ASCII art matching pokescript style
- Runs locally on consumer-grade GPUs
- Outputs 100% terminal-compatible ANSI color codes

## 🧠 Model Architecture

```
┌─────────────────┐
│  Input Image    │ (PNG/JPG, transparent)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Vision Encoder  │ (ViT-Tiny/Small, pretrained)
│  (Frozen)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Projection Layer│ (Vision → Text embeddings)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Text Decoder    │ (GPT-2 Small/DistilGPT2)
│  (Fine-tuned)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ ASCII Art Output│ (ANSI colored, pokescript style)
└─────────────────┘
```

### Components:
1. **Vision Encoder**: ViT-Tiny/Small (extracts visual features)
2. **Projection Layer**: Maps visual embeddings to text space
3. **Text Decoder**: GPT-2 generates ASCII art tokens
4. **Output**: Unicode + ANSI escape codes

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/pokeglyph.git
cd pokeglyph

# Install dependencies
pip install -r requirements.txt

# Download pretrained model (optional)
python scripts/download_model.py
```

### Usage

#### Generate by Name
```bash
pokegen pikachu
```

#### Generate by Image
```bash
pokegen --img path/to/charizard.png
```

#### Generate Shiny Variant
```bash
pokegen eevee --shiny
```

#### Save to File
```bash
pokegen mewtwo --output mewtwo.txt
```

## 📚 Dataset

The training dataset consists of paired examples:
- **Input**: Pokémon images (transparent, resized to ~40×40)
- **Output**: Pokescript ASCII art with ANSI colors

### Dataset Generation

```bash
# Download Pokémon images from PokeAPI
python scripts/download_pokemon_images.py

# Generate ASCII art using pokemon-colorscripts
python scripts/generate_ascii_dataset.py

# Create training dataset (JSONL format)
python scripts/create_dataset.py
```

## 🧮 Training

Optimized for 4GB VRAM:
- FP16/bfloat16 precision
- Gradient checkpointing
- Frozen vision encoder
- Micro-batching

```bash
# Train the model
python src/train.py --config configs/train_config.yaml

# Resume training
python src/train.py --config configs/train_config.yaml --resume checkpoints/last.ckpt
```

### Training Configuration

```yaml
# configs/train_config.yaml
model:
  vision_encoder: "google/vit-base-patch16-224-in21k"
  text_decoder: "gpt2"
  freeze_vision: true

training:
  batch_size: 4
  gradient_accumulation: 4
  mixed_precision: "fp16"
  max_epochs: 50
  learning_rate: 5e-5
```

## 💻 Requirements

### Hardware
- **Minimum**: 4GB VRAM GPU (GTX 1650, RTX 3050)
- **Recommended**: 6GB+ VRAM (RTX 3060, RTX 4060)
- **CPU**: Any modern multi-core processor
- **RAM**: 8GB+

### Software
- Python 3.8+
- PyTorch 2.0+
- CUDA 11.8+ (for GPU acceleration)

## 📁 Project Structure

```
pokeglyph/
├── src/
│   ├── model/
│   │   ├── vision_encoder.py      # ViT encoder
│   │   ├── text_decoder.py        # GPT-2 decoder
│   │   ├── projection.py          # Vision-to-text projection
│   │   └── pokegen_model.py       # Complete model
│   ├── data/
│   │   ├── dataset.py             # Dataset loader
│   │   ├── preprocessing.py       # Image preprocessing
│   │   └── augmentation.py        # Data augmentation
│   ├── training/
│   │   ├── trainer.py             # Training loop
│   │   └── optimizer.py           # Optimizer setup
│   ├── inference/
│   │   ├── generator.py           # ASCII generation
│   │   └── postprocess.py         # Output formatting
│   └── utils/
│       ├── pokeapi.py             # PokeAPI integration
│       ├── image_utils.py         # Image utilities
│       └── ansi_utils.py          # ANSI color utilities
├── scripts/
│   ├── download_pokemon_images.py # Download dataset
│   ├── generate_ascii_dataset.py  # Generate ASCII art
│   └── create_dataset.py          # Create training data
├── configs/
│   └── train_config.yaml          # Training configuration
├── data/
│   ├── images/                    # Pokémon images
│   ├── ascii/                     # ASCII art
│   └── dataset.jsonl              # Training dataset
├── models/
│   └── checkpoints/               # Model checkpoints
├── requirements.txt
└── README.md
```

## 🎨 Output Examples

```
                    ▄▄▄▄
                ▄████████▄
              ▄██████████████▄
            ▄████████▀▀████████▄
          ▄███████▀    ▀███████▄
         ████████        ████████
        ████████          ████████
        ███████            ███████
        ███████  ▄▄  ▄▄   ███████
         ██████  ██  ██   ██████
          █████            █████
           ████   ▀▀▀▀    ████
            ████        ████
              ████████████
                ▀██████▀
```

## 🌟 Technical Highlights

- **Compact VLM**: Tailored for ASCII art generation
- **Structured Output**: Learns grid-aligned formatting
- **ANSI Color Matching**: Reproduces pokescript color palette
- **Memory Efficient**: Gradient checkpointing + frozen encoder
- **Fast Training**: Converges in ~50 epochs on consumer GPUs

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [pokemon-colorscripts](https://github.com/acxz/pokescript) for the ASCII art style
- [PokeAPI](https://pokeapi.co/) for Pokémon data
- [Hugging Face](https://huggingface.co/) for pretrained models

## 📞 Contact

For questions or feedback, please open an issue on GitHub.

---

<div align="center">
Made with ❤️ by the PokéGlyph team
</div>
