# Frequently Asked Questions (FAQ)

## General Questions

### What is PokéGlyph?
PokéGlyph is an AI-powered tool that generates terminal-ready ASCII art of Pokémon using a Vision-to-Text model. It combines a Vision Transformer (ViT) with GPT-2 to create pokescript-style ASCII sprites.

### Why was this created?
To create a lightweight, locally-runnable AI model that can generate beautiful terminal art for Pokémon, useful for terminal customization, game development, and creative projects.

### Is this related to the official Pokémon franchise?
No, this is a fan project. Pokémon is owned by Nintendo/Game Freak/Creatures Inc. This project uses publicly available data from PokeAPI and generates ASCII art in the style of pokemon-colorscripts.

## Installation & Setup

### What are the system requirements?
**Minimum:**
- Python 3.8+
- 4GB VRAM GPU (GTX 1650, RTX 3050)
- 8GB RAM
- 10GB free disk space

**Recommended:**
- Python 3.10+
- 6GB+ VRAM GPU (RTX 3060, RTX 4060)
- 16GB RAM
- SSD storage

### Can I run this without a GPU?
Yes, but training will be extremely slow (10-20x slower). Inference works reasonably well on CPU for single images.

### Do I need pokemon-colorscripts installed?
Only for dataset generation. If you download a pre-generated dataset, you don't need it.

### How long does setup take?
- Installation: 5-10 minutes
- Dataset generation: 2-3 hours
- Training: 4-6 hours
- **Total: ~7-10 hours for complete setup**

## Dataset

### How large is the dataset?
- Images: ~2-3 GB
- ASCII art: ~50-100 MB
- Total: ~2.5-3.5 GB

### Can I use custom Pokémon or images?
Yes! Add your images to `data/images/`, generate ASCII art, update `ascii_dataset.json`, and regenerate the dataset.

### How many Pokémon are included?
The default setup downloads all 1025 Pokémon from Gen 1-9, including both normal and shiny variants (~2000 examples).

### What if I only want specific generations?
Use the `--max` parameter:
```bash
# Gen 1 only (1-151)
python scripts/download_pokemon_images.py --max 151

# Gen 1-2 (1-251)
python scripts/download_pokemon_images.py --max 251
```

## Training

### How long does training take?
**On RTX 3050 (4GB):**
- ~6-8 minutes per epoch
- 50 epochs = 4-6 hours

**On RTX 3060 (12GB):**
- ~3-4 minutes per epoch
- 50 epochs = 2-3 hours

### What if I get "Out of Memory" errors?
**Solutions:**
1. Reduce `batch_size` in config (try 2 or 1)
2. Increase `gradient_accumulation` (try 8 or 16)
3. Enable `freeze_vision: true`
4. Use `distilgpt2` instead of `gpt2`
5. Close other GPU applications
6. Enable `gradient_checkpointing: true`

### Can I stop and resume training?
Yes! Use the `--resume` flag:
```bash
python src/train.py --config configs/train_config.yaml --resume models/checkpoints/checkpoint_epoch_10.pt
```

### How do I know if training is working?
**Good signs:**
- Loss decreasing over time
- Validation loss improving
- Generated samples looking better
- No memory errors

**Typical loss values:**
- Initial: 8-10
- After 10 epochs: 4-6
- After 30 epochs: 2.5-3.5
- Final: 2-3

### Should I use the 4GB or 6GB config?
**Use 4GB config if:**
- You have 4-6GB VRAM
- Getting OOM errors
- Want faster training per epoch

**Use 6GB config if:**
- You have 8GB+ VRAM
- Want better quality
- Can afford longer training

## Generation

### How do I generate ASCII art?
```bash
# By name
pokegen pikachu

# Shiny variant
pokegen charizard --shiny

# From image
pokegen --img my_pokemon.png

# Save to file
pokegen mewtwo -o output.txt
```

### Why does my generated art look bad?
**Possible causes:**
1. **Not enough training**: Train for more epochs
2. **Poor temperature**: Try adjusting (0.5-0.9)
3. **Wrong model**: Ensure using best_model.pt
4. **Bad input image**: Use clean, transparent images

**Solutions:**
```bash
# Lower temperature for more consistent output
pokegen pikachu --temp 0.5

# Train longer
python src/train.py --config configs/train_config.yaml
```

### Can I generate animations?
Not currently supported, but could be added as a future feature.

### How do I change colors?
The model learns colors from the training data. To change colors, you'd need to:
1. Modify ASCII art in dataset with different colors
2. Retrain the model

## Technical

### What models are used?
- **Vision Encoder**: ViT-Base (google/vit-base-patch16-224-in21k)
- **Text Decoder**: GPT-2 Small (124M params) or DistilGPT2 (82M params)
- **Total parameters**: ~200-250M (most frozen)

### Why freeze the vision encoder?
**Advantages:**
- Saves ~40% VRAM
- Faster training
- Prevents overfitting
- Still good results

**Disadvantages:**
- Slightly lower quality ceiling
- Can't adapt to very different images

For best results with 6GB+ VRAM, use `freeze_vision: false`.

### How does the model work?
1. **Image Input**: Pokémon image → ViT encoder
2. **Vision Embeddings**: Image features extracted
3. **Projection**: Map to text space
4. **Text Generation**: GPT-2 generates ASCII tokens
5. **Output**: Terminal-ready ANSI art

### Can I use different models?
Yes! Edit config:
```yaml
model:
  vision_encoder: "google/vit-small-patch16-224"  # Smaller ViT
  text_decoder: "distilgpt2"  # Smaller GPT-2
```

### What is gradient accumulation?
A technique to simulate larger batch sizes:
- Batch size = 4, accumulation = 4
- Effective batch size = 16
- Uses same memory as batch size 4

## Troubleshooting

### "Model not found" error
**Solution:**
```bash
# Train the model first
python src/train.py --config configs/train_config.yaml

# Or download pretrained model
# (if available from releases)
```

### "Pokemon not found" error
**Cause:** Pokémon name typo or not in PokeAPI

**Solution:**
```bash
# Check spelling (lowercase, no spaces)
pokegen pikachu  # ✓
pokegen Pikachu  # ✗
pokegen mr-mime  # ✓
pokegen mr mime  # ✗
```

### Slow generation
**Solutions:**
1. Use GPU instead of CPU
2. Reduce `max_length`
3. Use `num_beams: 1`
4. Disable sampling: `--temp 0`

### Colors don't show in terminal
**Solutions:**
1. Use modern terminal (Windows Terminal, iTerm2)
2. Enable 24-bit color support
3. Check COLORTERM environment variable
4. Try different terminal emulator

## Best Practices

### Training Tips
1. Start with small dataset to test
2. Monitor validation loss
3. Save checkpoints regularly
4. Use Weights & Biases for tracking
5. Try different learning rates

### Generation Tips
1. Use clean, transparent input images
2. Adjust temperature for creativity vs consistency
3. Try different sampling parameters
4. Use beam search for quality (`num_beams: 3`)

### Performance Tips
1. Use SSD for dataset storage
2. Increase `num_workers` for faster loading
3. Enable mixed precision
4. Close other GPU applications
5. Use batch generation for multiple images

## Comparison with Alternatives

### vs. pokemon-colorscripts
**PokéGlyph:**
- ✅ Works with any image
- ✅ AI-generated
- ✅ Customizable
- ❌ Requires training

**pokemon-colorscripts:**
- ✅ Pre-made, instant
- ✅ Consistent quality
- ❌ Fixed set only
- ❌ No custom images

### vs. ASCII art converters
**PokéGlyph:**
- ✅ Learns pokescript style
- ✅ Better for Pokémon
- ✅ ANSI colors
- ❌ Requires training

**Generic converters:**
- ✅ Instant
- ✅ No setup
- ❌ Generic style
- ❌ May not match pokescript

## Future Plans

### Planned Features
- [ ] Web UI with Gradio
- [ ] Pre-trained model releases
- [ ] Video-to-ASCII animation
- [ ] Style variants
- [ ] Real-time API

### Contributing
See CONTRIBUTING.md for guidelines!

## Getting Help

### Where to ask questions?
1. Check this FAQ
2. Read documentation (README.md, QUICKSTART.md)
3. Search existing GitHub issues
4. Open a new issue with details

### What to include in bug reports?
- System specs (GPU, VRAM, OS, Python version)
- Full error message
- Steps to reproduce
- Configuration used
- What you've tried

## Additional Resources

- **Documentation**: README.md, QUICKSTART.md, PROJECT_OVERVIEW.md
- **Examples**: examples/usage_examples.py
- **Dataset Guide**: docs/DATASET.md
- **Contributing**: CONTRIBUTING.md

---

**Still have questions? Open an issue on GitHub!**
