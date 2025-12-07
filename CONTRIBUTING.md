# Contributing to PokéGlyph

Thank you for your interest in contributing to PokéGlyph! This document provides guidelines and instructions for contributing.

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please open an issue with:
- Clear description of the bug
- Steps to reproduce
- Expected vs actual behavior
- System information (OS, GPU, Python version)
- Error messages and stack traces
- Configuration used (if applicable)

### Suggesting Features

Feature requests are welcome! Please include:
- Clear description of the feature
- Use case and motivation
- Proposed implementation (optional)
- Potential challenges or considerations

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/pokeglyph.git
   cd pokeglyph
   ```

2. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow the code style guidelines
   - Add tests if applicable
   - Update documentation
   - Add type hints

4. **Test your changes**
   ```bash
   python test_setup.py
   # Run any relevant tests
   ```

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add: your feature description"
   ```

6. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

## 📝 Code Style Guidelines

### Python Code Style

- Follow PEP 8
- Use type hints
- Maximum line length: 100 characters
- Use docstrings for functions and classes

**Example:**
```python
def generate_ascii(image: Image.Image, 
                  temperature: float = 0.7) -> str:
    """
    Generate ASCII art from image.
    
    Args:
        image: Input PIL Image
        temperature: Sampling temperature
        
    Returns:
        Generated ASCII art string
    """
    # Implementation
    pass
```

### Documentation Style

- Use Markdown for documentation
- Include code examples
- Add comments for complex logic
- Keep README.md updated

### Commit Message Format

Use conventional commits:
```
<type>: <description>

[optional body]
[optional footer]
```

**Types:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation only
- `style:` Code style changes
- `refactor:` Code refactoring
- `test:` Adding tests
- `chore:` Maintenance tasks

**Examples:**
```
feat: add support for custom color palettes
fix: resolve memory leak in data loader
docs: update training guide with new parameters
```

## 🧪 Testing

### Running Tests

```bash
# Test installation
python test_setup.py

# Test specific module
python -m pytest tests/test_model.py

# Test with coverage
python -m pytest --cov=src tests/
```

### Writing Tests

Add tests for new features:
```python
# tests/test_generator.py
import pytest
from src.inference.generator import ASCIIGenerator

def test_generator_creation():
    """Test generator initialization."""
    generator = ASCIIGenerator("models/checkpoints/best_model.pt")
    assert generator is not None

def test_generation_from_name():
    """Test generation from Pokémon name."""
    generator = ASCIIGenerator("models/checkpoints/best_model.pt")
    result = generator.generate_from_name("pikachu")
    assert result is not None
    assert len(result) > 0
```

## 🎯 Development Areas

### High Priority
- [ ] Improve generation quality
- [ ] Optimize inference speed
- [ ] Expand test coverage
- [ ] Add more documentation

### Medium Priority
- [ ] Add more examples
- [ ] Create web UI
- [ ] Support more image formats
- [ ] Add video-to-ASCII support

### Low Priority
- [ ] Style variants
- [ ] Custom color palettes
- [ ] Animation support
- [ ] Browser extension

## 📚 Project Structure

Understanding the codebase:

```
src/
├── model/          # Model architecture
│   └── pokegen_model.py
├── data/           # Dataset handling
│   └── dataset.py
├── inference/      # Generation logic
│   └── generator.py
├── cli/            # CLI interface
│   └── pokegen.py
└── utils/          # Utilities
    ├── pokeapi.py
    ├── image_utils.py
    └── ansi_utils.py
```

### Adding New Features

**Example: Adding a new image filter**

1. Add function to `src/utils/image_utils.py`:
```python
def apply_pixelate(image: Image.Image, pixel_size: int = 5) -> Image.Image:
    """Apply pixelation effect to image."""
    # Implementation
    pass
```

2. Update generator to use it:
```python
# src/inference/generator.py
from ..utils.image_utils import apply_pixelate

def generate_from_image(self, image, pixelate=False):
    if pixelate:
        image = apply_pixelate(image)
    # Rest of implementation
```

3. Add CLI option:
```python
# src/cli/pokegen.py
@app.command()
def generate(
    pixelate: bool = typer.Option(False, "--pixelate", help="Apply pixelation")
):
    # Implementation
```

4. Document in README.md
5. Add tests
6. Submit PR

## 🐛 Debugging Tips

### Common Issues

**Out of Memory:**
- Reduce batch size in config
- Enable gradient checkpointing
- Freeze vision encoder

**Slow Training:**
- Increase num_workers
- Use SSD for data storage
- Enable mixed precision

**Poor Generation:**
- Train for more epochs
- Adjust temperature parameter
- Check dataset quality

### Debug Mode

Enable verbose logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Profiling

Profile training:
```bash
python -m cProfile -o profile.stats src/train.py --config configs/train_config.yaml
```

Analyze:
```python
import pstats
p = pstats.Stats('profile.stats')
p.sort_stats('cumulative').print_stats(20)
```

## 📖 Resources

### Documentation
- [PyTorch Docs](https://pytorch.org/docs/)
- [Transformers Docs](https://huggingface.co/docs/transformers)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)

### Related Projects
- [pokemon-colorscripts](https://gitlab.com/phoneybadger/pokemon-colorscripts)
- [PokeAPI](https://pokeapi.co/)
- [DALL-E](https://github.com/openai/DALL-E)

## 💬 Communication

### Getting Help
- Open an issue on GitHub
- Check existing issues and PRs
- Read documentation thoroughly

### Discussions
- Use GitHub Discussions for questions
- Share your generations!
- Propose ideas for feedback

## 🏆 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Credited in release notes
- Acknowledged in documentation

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## ✨ Thank You!

Your contributions make PokéGlyph better for everyone. Whether it's fixing a typo, reporting a bug, or adding a major feature - every contribution is valued!

---

**Happy Contributing! 🎮✨**

For questions, contact: [your-email@example.com]
