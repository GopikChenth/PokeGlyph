"""
Automatic dependency installer for RTX 3090 training
Run this script to install all required packages
"""

import subprocess
import sys
from pathlib import Path

def run_command(cmd, description):
    """Run a command and show progress."""
    print(f"\n{'='*60}")
    print(f"Installing: {description}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            check=True,
            capture_output=False,
            text=True
        )
        print(f"✓ {description} installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install {description}")
        print(f"Error: {e}")
        return False

def main():
    print("="*60)
    print("PokéGlyph Dependency Installer")
    print("="*60)
    print()
    print("This will install all required Python packages.")
    print("Estimated time: 5-10 minutes")
    print("Download size: ~3-4GB")
    print()
    
    # Ask for confirmation
    response = input("Continue? (y/n): ").lower().strip()
    if response != 'y':
        print("Installation cancelled.")
        sys.exit(0)
    
    # List of packages to install
    packages = [
        # PyTorch with CUDA support (check for CUDA availability)
        {
            'name': 'PyTorch (CUDA 11.8)',
            'cmd': f'{sys.executable} -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118',
            'fallback_name': 'PyTorch (CPU only)',
            'fallback_cmd': f'{sys.executable} -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu'
        },
        # Other packages
        {
            'name': 'Transformers (Hugging Face)',
            'cmd': f'{sys.executable} -m pip install transformers'
        },
        {
            'name': 'Pillow (Image Processing)',
            'cmd': f'{sys.executable} -m pip install pillow'
        },
        {
            'name': 'PyYAML (Configuration)',
            'cmd': f'{sys.executable} -m pip install pyyaml'
        },
        {
            'name': 'tqdm (Progress Bars)',
            'cmd': f'{sys.executable} -m pip install tqdm'
        },
        {
            'name': 'OpenCV (Image Processing)',
            'cmd': f'{sys.executable} -m pip install opencv-python-headless'
        }
    ]
    
    # Install each package
    failed = []
    for pkg in packages:
        success = run_command(pkg['cmd'], pkg['name'])
        
        # Try fallback if available and primary failed
        if not success and 'fallback_cmd' in pkg:
            print(f"\nTrying fallback installation...")
            success = run_command(pkg['fallback_cmd'], pkg['fallback_name'])
        
        if not success:
            failed.append(pkg['name'])
    
    # Summary
    print("\n" + "="*60)
    if not failed:
        print("✓ ALL PACKAGES INSTALLED SUCCESSFULLY!")
        print("="*60)
        print()
        print("Next steps:")
        print("1. Run: python check_setup.py")
        print("2. Then: python train_3090.py")
        print()
        sys.exit(0)
    else:
        print("✗ SOME PACKAGES FAILED TO INSTALL")
        print("="*60)
        print()
        print("Failed packages:")
        for pkg in failed:
            print(f"  - {pkg}")
        print()
        print("Try installing manually:")
        print("  pip install torch torchvision transformers pillow pyyaml tqdm opencv-python-headless")
        print()
        sys.exit(1)

if __name__ == '__main__':
    main()
