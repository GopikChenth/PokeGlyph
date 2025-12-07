"""
Generate ASCII art dataset using pokemon-colorscripts.
Note: Requires pokemon-colorscripts to be installed.
Install: https://gitlab.com/phoneybadger/pokemon-colorscripts
"""
import subprocess
import logging
import json
from pathlib import Path
from typing import Optional, List
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ASCIIDatasetGenerator:
    """Generate ASCII art using pokemon-colorscripts."""
    
    def __init__(self, 
                 metadata_path: str = "data/pokemon_metadata.json",
                 output_dir: str = "data/ascii"):
        """
        Initialize the generator.
        
        Args:
            metadata_path: Path to Pokémon metadata JSON
            output_dir: Directory to save ASCII art
        """
        self.metadata_path = Path(metadata_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load metadata
        with open(self.metadata_path, 'r') as f:
            self.metadata = json.load(f)
    
    def check_colorscripts_installed(self) -> bool:
        """Check if pokemon-colorscripts is installed."""
        try:
            result = subprocess.run(
                ['pokemon-colorscripts', '--help'],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except FileNotFoundError:
            return False
    
    def generate_ascii(self, pokemon_name: str, shiny: bool = False) -> Optional[str]:
        """
        Generate ASCII art for a Pokémon.
        
        Args:
            pokemon_name: Name of the Pokémon
            shiny: Whether to generate shiny variant
            
        Returns:
            ASCII art string or None if failed
        """
        try:
            cmd = ['pokemon-colorscripts', '-n', pokemon_name.capitalize()]
            
            if shiny:
                cmd.append('--shiny')
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0 and result.stdout:
                return result.stdout
            else:
                logger.warning(f"Failed to generate ASCII for {pokemon_name}: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error(f"Timeout generating ASCII for {pokemon_name}")
            return None
        except Exception as e:
            logger.error(f"Error generating ASCII for {pokemon_name}: {e}")
            return None
    
    def clean_ascii(self, ascii_art: str) -> str:
        """
        Clean and normalize ASCII art.
        
        Args:
            ascii_art: Raw ASCII art string
            
        Returns:
            Cleaned ASCII art
        """
        # Remove any trailing whitespace per line but keep structure
        lines = ascii_art.split('\n')
        cleaned_lines = [line.rstrip() for line in lines]
        
        # Remove empty lines at start and end
        while cleaned_lines and not cleaned_lines[0].strip():
            cleaned_lines.pop(0)
        while cleaned_lines and not cleaned_lines[-1].strip():
            cleaned_lines.pop()
        
        return '\n'.join(cleaned_lines)
    
    def generate_all(self) -> List[dict]:
        """
        Generate ASCII art for all Pokémon in metadata.
        
        Returns:
            List of dataset entries
        """
        if not self.check_colorscripts_installed():
            logger.error("pokemon-colorscripts is not installed!")
            logger.error("Install from: https://gitlab.com/phoneybadger/pokemon-colorscripts")
            return []
        
        dataset = []
        
        for pokemon in self.metadata:
            pokemon_id = pokemon['id']
            name = pokemon['name']
            
            logger.info(f"Generating ASCII for {name} (#{pokemon_id})...")
            
            # Generate normal variant
            if 'normal' in pokemon['images']:
                ascii_art = self.generate_ascii(name, shiny=False)
                
                if ascii_art:
                    ascii_art = self.clean_ascii(ascii_art)
                    
                    # Save to file
                    output_path = self.output_dir / f"{pokemon_id:04d}_{name}.txt"
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(ascii_art)
                    
                    dataset.append({
                        'pokemon_id': pokemon_id,
                        'name': name,
                        'image_path': pokemon['images']['normal'],
                        'ascii_path': str(output_path),
                        'shiny': False
                    })
                    
                    logger.info(f"✓ Generated normal {name}")
            
            # Generate shiny variant
            if 'shiny' in pokemon['images']:
                ascii_art = self.generate_ascii(name, shiny=True)
                
                if ascii_art:
                    ascii_art = self.clean_ascii(ascii_art)
                    
                    # Save to file
                    output_path = self.output_dir / f"{pokemon_id:04d}_{name}_shiny.txt"
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(ascii_art)
                    
                    dataset.append({
                        'pokemon_id': pokemon_id,
                        'name': name,
                        'image_path': pokemon['images']['shiny'],
                        'ascii_path': str(output_path),
                        'shiny': True
                    })
                    
                    logger.info(f"✓ Generated shiny {name}")
        
        logger.info(f"✓ Generated {len(dataset)} ASCII sprites!")
        return dataset


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate ASCII art dataset")
    parser.add_argument('--metadata', type=str, default='data/pokemon_metadata.json',
                        help='Path to Pokémon metadata JSON')
    parser.add_argument('--output', type=str, default='data/ascii',
                        help='Output directory for ASCII art')
    
    args = parser.parse_args()
    
    generator = ASCIIDatasetGenerator(
        metadata_path=args.metadata,
        output_dir=args.output
    )
    
    dataset = generator.generate_all()
    
    # Save dataset index
    if dataset:
        output_path = Path(args.output).parent / 'ascii_dataset.json'
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2)
        
        logger.info(f"✓ Dataset index saved to {output_path}")


if __name__ == "__main__":
    main()
