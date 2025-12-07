"""
Pre-flight check script for RTX 3090 training
Run this BEFORE starting training to catch issues early
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check Python version."""
    version = sys.version_info
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("✗ ERROR: Python 3.8+ required")
        return False
    if version.major == 3 and version.minor >= 12:
        print("⚠ WARNING: Python 3.12+ may have dependency issues")
        print("  Recommended: Python 3.8-3.11")
    return True

def check_dependencies():
    """Check if all dependencies are installed."""
    required = {
        'torch': 'PyTorch',
        'transformers': 'Transformers',
        'PIL': 'Pillow',
        'yaml': 'PyYAML',
        'tqdm': 'tqdm',
        'cv2': 'opencv-python-headless'
    }
    
    all_ok = True
    for module, name in required.items():
        try:
            __import__(module)
            print(f"✓ {name} installed")
        except ImportError:
            print(f"✗ ERROR: {name} not installed")
            print(f"  Install with: pip install {name.lower()}")
            all_ok = False
    
    return all_ok

def check_cuda():
    """Check CUDA availability."""
    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            vram = torch.cuda.get_device_properties(0).total_memory / 1e9
            print(f"✓ GPU detected: {gpu_name}")
            print(f"✓ VRAM: {vram:.1f} GB")
            
            if vram < 20:
                print(f"⚠ WARNING: Heavy model needs ~22GB VRAM, you have {vram:.1f}GB")
                print("  Consider reducing batch_size in train_config_3090.yaml")
            
            return True
        else:
            print("✗ ERROR: CUDA not available")
            print("  Training will be VERY slow on CPU")
            return False
    except Exception as e:
        print(f"✗ ERROR checking CUDA: {e}")
        return False

def check_files():
    """Check if required files exist."""
    base_dir = Path(__file__).parent.parent
    
    required_files = {
        'Config': base_dir / '3090' / 'train_config_3090.yaml',
        'Train Data': base_dir / 'data' / 'dataset_train.jsonl',
        'Val Data': base_dir / 'data' / 'dataset_val.jsonl',
    }
    
    all_ok = True
    for name, path in required_files.items():
        if path.exists():
            size = path.stat().st_size / 1e6
            print(f"✓ {name}: {path.name} ({size:.1f} MB)")
        else:
            print(f"✗ ERROR: {name} not found: {path}")
            all_ok = False
    
    return all_ok

def check_disk_space():
    """Check available disk space."""
    try:
        import shutil
        base_dir = Path(__file__).parent.parent
        stat = shutil.disk_usage(base_dir)
        free_gb = stat.free / 1e9
        
        if free_gb > 10:
            print(f"✓ Disk space: {free_gb:.1f} GB available")
            return True
        elif free_gb > 5:
            print(f"⚠ WARNING: Only {free_gb:.1f} GB free")
            print("  Recommended: 10GB+ for safe training")
            return True
        else:
            print(f"✗ ERROR: Only {free_gb:.1f} GB free")
            print("  Training needs ~10GB total (models + checkpoints)")
            return False
    except Exception as e:
        print(f"⚠ Could not check disk space: {e}")
        return True

def check_internet():
    """Check internet connectivity (for first-time model downloads)."""
    try:
        import socket
        socket.create_connection(("huggingface.co", 443), timeout=3)
        print("✓ Internet connection available")
        print("  (Needed for first-time model downloads)")
        return True
    except OSError:
        print("⚠ WARNING: No internet connection")
        print("  First run requires internet to download models (~3GB)")
        print("  If models are already cached, this is OK")
        return True  # Don't fail on this

def main():
    print("="*60)
    print("PokéGlyph Pre-Flight Check")
    print("="*60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("CUDA/GPU", check_cuda),
        ("Required Files", check_files),
        ("Disk Space", check_disk_space),
        ("Internet", check_internet),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n[{name}]")
        results.append(check_func())
    
    print("\n" + "="*60)
    if all(results):
        print("✓ ALL CHECKS PASSED!")
        print("Ready to start training with: python train_3090.py")
    else:
        print("✗ SOME CHECKS FAILED")
        print("Fix the errors above before starting training")
        sys.exit(1)
    print("="*60)

if __name__ == '__main__':
    main()
