"""
ASCII art generator for inference.
"""
import torch
from PIL import Image
from pathlib import Path
from typing import Optional, Union
import logging

from ..model.pokegen_model import VisionToASCIIModel
from ..utils.image_utils import preprocess_pokemon_image, image_to_tensor
from ..utils.pokeapi import download_sprite_sync
from ..utils.ansi_utils import format_ascii_art
from transformers import GPT2Tokenizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ASCIIGenerator:
    """Generate ASCII art from Pokémon images."""
    
    def __init__(self,
                 model_path: str,
                 device: Optional[str] = None):
        """
        Initialize generator.
        
        Args:
            model_path: Path to trained model checkpoint
            device: Device to use ('cuda' or 'cpu', None for auto)
        """
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
        
        # Load tokenizer
        self.tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
        self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load model
        logger.info(f"Loading model from {model_path}")
        checkpoint = torch.load(model_path, map_location=self.device)
        
        # Create model with config from checkpoint
        config = checkpoint.get('config', {})
        self.model = VisionToASCIIModel(
            vision_model_name=config.get('vision_model', 'google/vit-base-patch16-224-in21k'),
            text_model_name=config.get('text_model', 'gpt2'),
            freeze_vision=True
        )
        
        # Load weights
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model = self.model.to(self.device)
        self.model.eval()
        
        logger.info("Model loaded successfully")
    
    @torch.no_grad()
    def generate_from_image(self,
                           image: Union[str, Path, Image.Image],
                           max_length: int = 1024,
                           temperature: float = 0.7,
                           top_p: float = 0.9,
                           num_beams: int = 1) -> str:
        """
        Generate ASCII art from an image.
        
        Args:
            image: Path to image file or PIL Image
            max_length: Maximum generation length
            temperature: Sampling temperature (higher = more random)
            top_p: Top-p sampling parameter
            num_beams: Number of beams for beam search
            
        Returns:
            Generated ASCII art string
        """
        # Load image if path provided
        if isinstance(image, (str, Path)):
            image = Image.open(image).convert('RGBA')
        
        # Preprocess image
        image = preprocess_pokemon_image(image, target_size=(224, 224))
        
        # Convert to tensor
        image_tensor = torch.from_numpy(image_to_tensor(image, normalize=True))
        image_tensor = image_tensor.unsqueeze(0).to(self.device)
        
        # Generate
        outputs = self.model.generate(
            pixel_values=image_tensor,
            max_length=max_length,
            temperature=temperature,
            top_p=top_p,
            num_beams=num_beams,
            do_sample=temperature > 0
        )
        
        # Decode
        ascii_art = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        return ascii_art
    
    @torch.no_grad()
    def generate_from_name(self,
                          pokemon_name: str,
                          shiny: bool = False,
                          **generate_kwargs) -> Optional[str]:
        """
        Generate ASCII art from Pokémon name.
        
        Args:
            pokemon_name: Name of the Pokémon
            shiny: Whether to use shiny variant
            **generate_kwargs: Additional generation parameters
            
        Returns:
            Generated ASCII art string or None if failed
        """
        # Download sprite from PokeAPI
        logger.info(f"Downloading sprite for {pokemon_name}...")
        image = download_sprite_sync(pokemon_name, shiny=shiny)
        
        if image is None:
            logger.error(f"Failed to download sprite for {pokemon_name}")
            return None
        
        logger.info(f"Generating ASCII art for {pokemon_name}...")
        
        # Generate ASCII art
        ascii_art = self.generate_from_image(image, **generate_kwargs)
        
        return ascii_art
    
    def generate_and_save(self,
                         pokemon_name_or_path: str,
                         output_path: str,
                         shiny: bool = False,
                         **generate_kwargs):
        """
        Generate ASCII art and save to file.
        
        Args:
            pokemon_name_or_path: Pokémon name or path to image
            output_path: Path to save ASCII art
            shiny: Whether to use shiny variant (only for name input)
            **generate_kwargs: Additional generation parameters
        """
        # Check if input is a file path
        if Path(pokemon_name_or_path).exists():
            ascii_art = self.generate_from_image(pokemon_name_or_path, **generate_kwargs)
        else:
            ascii_art = self.generate_from_name(pokemon_name_or_path, shiny=shiny, **generate_kwargs)
        
        if ascii_art:
            # Format and save
            ascii_art = format_ascii_art(ascii_art)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(ascii_art)
            
            logger.info(f"ASCII art saved to {output_path}")
        else:
            logger.error("Failed to generate ASCII art")
    
    def generate_batch(self,
                      images: list[Union[str, Path, Image.Image]],
                      **generate_kwargs) -> list[str]:
        """
        Generate ASCII art for multiple images.
        
        Args:
            images: List of image paths or PIL Images
            **generate_kwargs: Additional generation parameters
            
        Returns:
            List of generated ASCII art strings
        """
        results = []
        
        for image in images:
            try:
                ascii_art = self.generate_from_image(image, **generate_kwargs)
                results.append(ascii_art)
            except Exception as e:
                logger.error(f"Error generating ASCII for {image}: {e}")
                results.append(None)
        
        return results


def create_generator(model_path: str, device: Optional[str] = None) -> ASCIIGenerator:
    """
    Create an ASCII generator.
    
    Args:
        model_path: Path to trained model
        device: Device to use
        
    Returns:
        ASCIIGenerator instance
    """
    return ASCIIGenerator(model_path, device)
