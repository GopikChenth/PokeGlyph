"""
PyTorch dataset for Pokémon image to ASCII art.
"""
import json
import torch
from torch.utils.data import Dataset
from PIL import Image
from pathlib import Path
from typing import Optional, Dict, Callable
import logging

from ..utils.image_utils import preprocess_pokemon_image, image_to_tensor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PokemonASCIIDataset(Dataset):
    """Dataset for Pokémon image to ASCII art training."""
    
    def __init__(self,
                 jsonl_path: str,
                 image_size: int = 224,
                 max_ascii_length: int = 1024,
                 tokenizer: Optional[Callable] = None,
                 image_transform: Optional[Callable] = None,
                 augment: bool = False):
        """
        Initialize dataset.
        
        Args:
            jsonl_path: Path to JSONL dataset file
            image_size: Size to resize images to
            max_ascii_length: Maximum length of ASCII output
            tokenizer: Tokenizer for ASCII text
            image_transform: Additional image transforms
            augment: Whether to apply data augmentation
        """
        self.jsonl_path = Path(jsonl_path)
        self.image_size = image_size
        self.max_ascii_length = max_ascii_length
        self.tokenizer = tokenizer
        self.image_transform = image_transform
        self.augment = augment
        
        # Load dataset
        self.data = self._load_dataset()
        
        logger.info(f"Loaded {len(self.data)} examples from {jsonl_path}")
    
    def _load_dataset(self) -> list[Dict]:
        """Load dataset from JSONL file."""
        data = []
        
        with open(self.jsonl_path, 'r', encoding='utf-8') as f:
            for line in f:
                entry = json.loads(line.strip())
                
                # Verify files exist
                if Path(entry['image_path']).exists():
                    data.append(entry)
                else:
                    logger.warning(f"Image not found: {entry['image_path']}")
        
        return data
    
    def __len__(self) -> int:
        """Get dataset length."""
        return len(self.data)
    
    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        """
        Get a single example.
        
        Args:
            idx: Index of example
            
        Returns:
            Dictionary with 'image', 'ascii_text', 'input_ids', 'attention_mask'
        """
        entry = self.data[idx]
        
        # Load and preprocess image
        image = Image.open(entry['image_path']).convert('RGBA')
        image = preprocess_pokemon_image(
            image,
            target_size=(self.image_size, self.image_size),
            remove_bg=False,  # Already removed in dataset creation
            crop=True
        )
        
        # Apply additional transforms if provided
        if self.image_transform:
            image = self.image_transform(image)
        
        # Convert to tensor
        image_tensor = torch.from_numpy(image_to_tensor(image, normalize=True))
        
        # Get ASCII text
        ascii_text = entry['ascii_art']
        
        # Tokenize if tokenizer provided
        result = {
            'image': image_tensor,
            'ascii_text': ascii_text,
            'pokemon_name': entry['name'],
            'pokemon_id': entry['pokemon_id'],
            'is_shiny': entry['shiny']
        }
        
        if self.tokenizer:
            encoding = self.tokenizer(
                ascii_text,
                max_length=self.max_ascii_length,
                padding='max_length',
                truncation=True,
                return_tensors='pt'
            )
            
            result['input_ids'] = encoding['input_ids'].squeeze(0)
            result['attention_mask'] = encoding['attention_mask'].squeeze(0)
        
        return result
    
    def get_pokemon_by_name(self, name: str) -> Optional[Dict]:
        """
        Get dataset entry by Pokémon name.
        
        Args:
            name: Pokémon name
            
        Returns:
            Dataset entry or None if not found
        """
        name = name.lower()
        for entry in self.data:
            if entry['name'].lower() == name:
                return entry
        return None


def create_dataloaders(train_path: str,
                       val_path: str,
                       batch_size: int = 8,
                       image_size: int = 224,
                       tokenizer: Optional[Callable] = None,
                       num_workers: int = 4) -> tuple:
    """
    Create train and validation dataloaders.
    
    Args:
        train_path: Path to training JSONL
        val_path: Path to validation JSONL
        batch_size: Batch size
        image_size: Image size for model input
        tokenizer: Tokenizer for ASCII text
        num_workers: Number of worker processes
        
    Returns:
        Tuple of (train_loader, val_loader)
    """
    from torch.utils.data import DataLoader
    
    train_dataset = PokemonASCIIDataset(
        train_path,
        image_size=image_size,
        tokenizer=tokenizer,
        augment=True
    )
    
    val_dataset = PokemonASCIIDataset(
        val_path,
        image_size=image_size,
        tokenizer=tokenizer,
        augment=False
    )
    
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=True,
        drop_last=True
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True
    )
    
    return train_loader, val_loader
