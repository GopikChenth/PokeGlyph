"""
Quick test script to verify installation and generate a sample.
"""
import sys
import torch
from pathlib import Path

def check_dependencies():
    """Check if all dependencies are installed."""
    print("🔍 Checking dependencies...")
    
    required = {
        'torch': 'PyTorch',
        'transformers': 'Transformers',
        'PIL': 'Pillow',
        'requests': 'Requests',
        'yaml': 'PyYAML',
        'typer': 'Typer'
    }
    
    missing = []
    for module, name in required.items():
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError:
            print(f"  ✗ {name} (missing)")
            missing.append(name)
    
    if missing:
        print(f"\n❌ Missing dependencies: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("\n✅ All dependencies installed!")
    return True


def check_cuda():
    """Check CUDA availability."""
    print("\n🔍 Checking CUDA...")
    
    if torch.cuda.is_available():
        print(f"  ✓ CUDA available")
        print(f"  GPU: {torch.cuda.get_device_name(0)}")
        print(f"  VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
    else:
        print(f"  ⚠ CUDA not available (CPU mode)")
    
    return True


def check_dataset():
    """Check if dataset exists."""
    print("\n🔍 Checking dataset...")
    
    train_path = Path("data/dataset_train.jsonl")
    val_path = Path("data/dataset_val.jsonl")
    
    if train_path.exists() and val_path.exists():
        print(f"  ✓ Training dataset found")
        print(f"  ✓ Validation dataset found")
        
        # Count samples
        with open(train_path, 'r') as f:
            train_samples = sum(1 for _ in f)
        with open(val_path, 'r') as f:
            val_samples = sum(1 for _ in f)
        
        print(f"  Train samples: {train_samples}")
        print(f"  Val samples: {val_samples}")
        return True
    else:
        print(f"  ⚠ Dataset not found")
        print(f"  Run dataset generation scripts first:")
        print(f"    1. python scripts/download_pokemon_images.py")
        print(f"    2. python scripts/generate_ascii_dataset.py")
        print(f"    3. python scripts/create_dataset.py")
        return False


def check_model():
    """Check if trained model exists."""
    print("\n🔍 Checking trained model...")
    
    model_path = Path("models/checkpoints/best_model.pt")
    
    if model_path.exists():
        print(f"  ✓ Trained model found")
        
        # Load and check model
        checkpoint = torch.load(model_path, map_location='cpu')
        print(f"  Epoch: {checkpoint.get('epoch', 'unknown')}")
        return True
    else:
        print(f"  ⚠ Trained model not found")
        print(f"  Train the model first:")
        print(f"    python src/train.py --config configs/train_config.yaml")
        return False


def test_inference():
    """Test inference if model is available."""
    print("\n🧪 Testing inference...")
    
    model_path = Path("models/checkpoints/best_model.pt")
    
    if not model_path.exists():
        print(f"  ⚠ Skipping (no trained model)")
        return False
    
    try:
        from src.inference.generator import create_generator
        from src.utils.pokeapi import download_sprite_sync
        
        print(f"  Loading model...")
        generator = create_generator(str(model_path))
        
        print(f"  Downloading test sprite (Pikachu)...")
        image = download_sprite_sync("pikachu")
        
        if image is None:
            print(f"  ✗ Failed to download sprite")
            return False
        
        print(f"  Generating ASCII art...")
        ascii_art = generator.generate_from_image(image, max_length=512)
        
        print(f"\n  ✓ Generation successful!")
        print(f"\n--- Generated ASCII Art ---")
        print(ascii_art[:200] + "..." if len(ascii_art) > 200 else ascii_art)
        print(f"--- End ---\n")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main test function."""
    print("=" * 60)
    print("PokéGlyph - Installation & Environment Test")
    print("=" * 60)
    
    # Run all checks
    checks = {
        'Dependencies': check_dependencies(),
        'CUDA': check_cuda(),
        'Dataset': check_dataset(),
        'Model': check_model()
    }
    
    # Test inference if everything is ready
    if checks['Dependencies'] and checks['Model']:
        checks['Inference'] = test_inference()
    
    # Summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    for name, status in checks.items():
        status_icon = "✅" if status else "⚠️"
        print(f"{status_icon} {name}")
    
    all_passed = all(checks.values())
    
    if all_passed:
        print("\n🎉 Everything is ready!")
        print("You can now use: pokegen pikachu")
    else:
        print("\n⚠️  Some checks failed. Follow the instructions above.")
    
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
