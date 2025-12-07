"""
Convert pokescript repository data to PokéGlyph training dataset.
"""
import json
import logging
from pathlib import Path
from typing import List, Dict
import shutil

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def convert_pokescript_to_dataset():
    """Convert pokescript colorscripts to training dataset."""
    
    # Paths
    pokescript_dir = Path("data/pokescript/colorscripts/regular")
    pokescript_shiny_dir = Path("data/pokescript/colorscripts/shiny")
    output_images_dir = Path("data/images")
    output_ascii_dir = Path("data/ascii")
    
    # Create output directories
    output_images_dir.mkdir(parents=True, exist_ok=True)
    output_ascii_dir.mkdir(parents=True, exist_ok=True)
    
    dataset = []
    
    # Process regular colorscripts
    if pokescript_dir.exists():
        logger.info("Processing regular colorscripts...")
        for ascii_file in pokescript_dir.glob("*"):
            if ascii_file.is_file():
                process_colorscript(ascii_file, output_ascii_dir, dataset, shiny=False)
    
    # Process shiny colorscripts
    if pokescript_shiny_dir.exists():
        logger.info("Processing shiny colorscripts...")
        for ascii_file in pokescript_shiny_dir.glob("*"):
            if ascii_file.is_file():
                process_colorscript(ascii_file, output_ascii_dir, dataset, shiny=True)
    
    logger.info(f"Processed {len(dataset)} colorscripts")
    
    # Save dataset index
    output_path = Path("data/ascii_dataset.json")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, indent=2)
    
    logger.info(f"Dataset index saved to {output_path}")
    
    return dataset


def process_colorscript(ascii_file: Path, output_dir: Path, dataset: List[Dict], shiny: bool):
    """Process a single colorscript file."""
    
    # Get pokemon name from filename
    pokemon_name = ascii_file.stem
    
    # Extract pokemon ID from name if possible (format: 001-name or just name)
    parts = pokemon_name.split('-', 1)
    if len(parts) == 2 and parts[0].isdigit():
        pokemon_id = int(parts[0])
        name = parts[1]
    else:
        # No ID in filename, use hash or sequential
        pokemon_id = hash(pokemon_name) % 10000
        name = pokemon_name
    
    # Copy colorscript to output directory
    suffix = "_shiny" if shiny else ""
    output_file = output_dir / f"{pokemon_id:04d}_{name}{suffix}.txt"
    
    try:
        shutil.copy(ascii_file, output_file)
        
        # Add to dataset
        dataset.append({
            'pokemon_id': pokemon_id,
            'name': name,
            'image_path': f"data/images/{pokemon_id:04d}_{name}{suffix}.png",  # Placeholder
            'ascii_path': str(output_file),
            'shiny': shiny
        })
        
        logger.debug(f"Processed {name} (shiny={shiny})")
        
    except Exception as e:
        logger.error(f"Error processing {pokemon_name}: {e}")


def main():
    """Main function."""
    logger.info("Converting pokescript data to training dataset...")
    logger.info("=" * 60)
    
    dataset = convert_pokescript_to_dataset()
    
    logger.info("=" * 60)
    logger.info(f"✓ Conversion complete!")
    logger.info(f"  Total entries: {len(dataset)}")
    logger.info(f"  Regular: {sum(1 for e in dataset if not e['shiny'])}")
    logger.info(f"  Shiny: {sum(1 for e in dataset if e['shiny'])}")
    logger.info("")
    logger.info("Next steps:")
    logger.info("  1. Download Pokémon images: python scripts/download_pokemon_images.py")
    logger.info("  2. Create training dataset: python scripts/create_dataset.py")


if __name__ == "__main__":
    main()
