"""
Create training dataset in JSONL format from images and ASCII art.
"""
import json
import logging
from pathlib import Path
from typing import List, Dict
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatasetCreator:
    """Create training dataset from images and ASCII art."""
    
    def __init__(self,
                 ascii_dataset_path: str = "data/ascii_dataset.json",
                 output_path: str = "data/dataset.jsonl",
                 train_split: float = 0.9):
        """
        Initialize dataset creator.
        
        Args:
            ascii_dataset_path: Path to ASCII dataset JSON
            output_path: Output path for JSONL dataset
            train_split: Fraction of data for training (rest is validation)
        """
        self.ascii_dataset_path = Path(ascii_dataset_path)
        self.output_path = Path(output_path)
        self.train_split = train_split
        
        # Load ASCII dataset
        with open(self.ascii_dataset_path, 'r') as f:
            self.ascii_dataset = json.load(f)
    
    def verify_files_exist(self) -> List[Dict]:
        """Verify that all image and ASCII files exist."""
        valid_entries = []
        
        for entry in self.ascii_dataset:
            image_path = Path(entry['image_path'])
            ascii_path = Path(entry['ascii_path'])
            
            if image_path.exists() and ascii_path.exists():
                valid_entries.append(entry)
            else:
                logger.warning(f"Missing files for {entry['name']}: "
                              f"image={image_path.exists()}, ascii={ascii_path.exists()}")
        
        logger.info(f"✓ Verified {len(valid_entries)}/{len(self.ascii_dataset)} entries")
        return valid_entries
    
    def create_dataset(self) -> tuple[List[Dict], List[Dict]]:
        """
        Create training and validation datasets.
        
        Returns:
            Tuple of (train_dataset, val_dataset)
        """
        valid_entries = self.verify_files_exist()
        
        # Shuffle for random split
        random.shuffle(valid_entries)
        
        # Split into train/val
        split_idx = int(len(valid_entries) * self.train_split)
        train_data = valid_entries[:split_idx]
        val_data = valid_entries[split_idx:]
        
        logger.info(f"✓ Train: {len(train_data)}, Val: {len(val_data)}")
        
        return train_data, val_data
    
    def save_jsonl(self, data: List[Dict], output_path: Path):
        """Save dataset in JSONL format."""
        with open(output_path, 'w', encoding='utf-8') as f:
            for entry in data:
                # Read ASCII content
                with open(entry['ascii_path'], 'r', encoding='utf-8') as ascii_file:
                    ascii_content = ascii_file.read()
                
                # Create dataset entry
                dataset_entry = {
                    'pokemon_id': entry['pokemon_id'],
                    'name': entry['name'],
                    'image_path': entry['image_path'],
                    'ascii_art': ascii_content,
                    'shiny': entry['shiny']
                }
                
                f.write(json.dumps(dataset_entry, ensure_ascii=False) + '\n')
    
    def create_and_save(self):
        """Create and save training and validation datasets."""
        train_data, val_data = self.create_dataset()
        
        # Save train dataset
        train_path = self.output_path.parent / f"{self.output_path.stem}_train.jsonl"
        self.save_jsonl(train_data, train_path)
        logger.info(f"✓ Saved training dataset to {train_path}")
        
        # Save validation dataset
        val_path = self.output_path.parent / f"{self.output_path.stem}_val.jsonl"
        self.save_jsonl(val_data, val_path)
        logger.info(f"✓ Saved validation dataset to {val_path}")
        
        # Save statistics
        stats = {
            'total': len(train_data) + len(val_data),
            'train': len(train_data),
            'val': len(val_data),
            'train_split': self.train_split,
            'shiny_count': sum(1 for e in train_data + val_data if e['shiny'])
        }
        
        stats_path = self.output_path.parent / 'dataset_stats.json'
        with open(stats_path, 'w') as f:
            json.dump(stats, f, indent=2)
        
        logger.info(f"✓ Dataset statistics saved to {stats_path}")
        logger.info(f"  Total: {stats['total']} | Train: {stats['train']} | Val: {stats['val']}")
        logger.info(f"  Shiny variants: {stats['shiny_count']}")


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Create training dataset")
    parser.add_argument('--input', type=str, default='data/ascii_dataset.json',
                        help='Path to ASCII dataset JSON')
    parser.add_argument('--output', type=str, default='data/dataset.jsonl',
                        help='Output path for JSONL dataset')
    parser.add_argument('--train-split', type=float, default=0.9,
                        help='Training split ratio (default: 0.9)')
    parser.add_argument('--seed', type=int, default=42,
                        help='Random seed for reproducibility')
    
    args = parser.parse_args()
    
    # Set random seed
    random.seed(args.seed)
    
    creator = DatasetCreator(
        ascii_dataset_path=args.input,
        output_path=args.output,
        train_split=args.train_split
    )
    
    creator.create_and_save()


if __name__ == "__main__":
    main()
