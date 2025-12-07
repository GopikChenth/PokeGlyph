"""
Create a minimal training dataset from existing ASCII art.
This creates synthetic image-ASCII pairs for quick training setup.
"""
import json
import logging
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_minimal_dataset():
    """Create minimal dataset from ASCII files only."""
    
    ascii_dir = Path("data/ascii")
    images_dir = Path("data/images")
    images_dir.mkdir(parents=True, exist_ok=True)
    
    # Load ASCII dataset
    with open("data/ascii_dataset.json", 'r') as f:
        ascii_dataset = json.load(f)
    
    training_data = []
    
    logger.info(f"Creating minimal dataset from {len(ascii_dataset)} ASCII files...")
    
    for idx, entry in enumerate(ascii_dataset):
        ascii_path = Path(entry['ascii_path'])
        
        if not ascii_path.exists():
            continue
        
        # Read ASCII art
        with open(ascii_path, 'r', encoding='utf-8') as f:
            ascii_content = f.read()
        
        # Create placeholder image (will be replaced with real images later)
        image_path = Path(entry['image_path'])
        if not image_path.exists():
            create_placeholder_image(image_path, entry['name'])
        
        # Add to training data
        training_data.append({
            'pokemon_id': entry['pokemon_id'],
            'name': entry['name'],
            'image_path': str(image_path),
            'ascii_art': ascii_content,
            'shiny': entry['shiny']
        })
        
        if (idx + 1) % 100 == 0:
            logger.info(f"Processed {idx + 1}/{len(ascii_dataset)}")
    
    # Split into train/val
    random.shuffle(training_data)
    split_idx = int(len(training_data) * 0.9)
    train_data = training_data[:split_idx]
    val_data = training_data[split_idx:]
    
    # Save JSONL files
    save_jsonl(train_data, "data/dataset_train.jsonl")
    save_jsonl(val_data, "data/dataset_val.jsonl")
    
    # Save stats
    stats = {
        'total': len(training_data),
        'train': len(train_data),
        'val': len(val_data),
        'shiny_count': sum(1 for e in training_data if e['shiny'])
    }
    
    with open("data/dataset_stats.json", 'w') as f:
        json.dump(stats, f, indent=2)
    
    logger.info(f"✓ Dataset created!")
    logger.info(f"  Train: {len(train_data)}")
    logger.info(f"  Val: {len(val_data)}")
    logger.info(f"  Total: {len(training_data)}")
    
    return stats


def create_placeholder_image(path: Path, name: str):
    """Create a simple placeholder image."""
    path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create a simple colored square
    img = Image.new('RGB', (224, 224), color=(random.randint(50, 200), 
                                               random.randint(50, 200), 
                                               random.randint(50, 200)))
    
    # Save
    img.save(path)


def save_jsonl(data, path):
    """Save data in JSONL format."""
    with open(path, 'w', encoding='utf-8') as f:
        for entry in data:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    logger.info(f"Saved {len(data)} entries to {path}")


def main():
    """Main function."""
    logger.info("Creating minimal training dataset...")
    logger.info("=" * 60)
    
    random.seed(42)
    stats = create_minimal_dataset()
    
    logger.info("=" * 60)
    logger.info("✓ Dataset ready for training!")
    logger.info("")
    logger.info("Start training with:")
    logger.info("  python src/train.py --config configs/train_config.yaml")


if __name__ == "__main__":
    main()
