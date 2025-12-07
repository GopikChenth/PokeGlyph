"""
Download Pokémon images from PokeAPI for training dataset.
"""
import asyncio
import aiohttp
import json
import logging
from pathlib import Path
from typing import Optional, List
from PIL import Image
import io

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PokemonImageDownloader:
    """Download Pokémon images from PokeAPI."""
    
    BASE_URL = "https://pokeapi.co/api/v2"
    
    def __init__(self, output_dir: str = "data/images", max_pokemon: int = 1025):
        """
        Initialize the downloader.
        
        Args:
            output_dir: Directory to save images
            max_pokemon: Maximum number of Pokémon to download (Gen 1-9)
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.max_pokemon = max_pokemon
        self.metadata = []
        
    async def fetch_pokemon_data(self, session: aiohttp.ClientSession, pokemon_id: int) -> Optional[dict]:
        """Fetch Pokémon data from PokeAPI."""
        try:
            url = f"{self.BASE_URL}/pokemon/{pokemon_id}"
            async with session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.warning(f"Failed to fetch Pokémon {pokemon_id}: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error fetching Pokémon {pokemon_id}: {e}")
            return None
    
    async def download_image(self, session: aiohttp.ClientSession, url: str, output_path: Path) -> bool:
        """Download and save an image."""
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    image_data = await response.read()
                    
                    # Open and save as PNG (ensuring transparency)
                    image = Image.open(io.BytesIO(image_data))
                    
                    # Convert to RGBA if not already
                    if image.mode != 'RGBA':
                        image = image.convert('RGBA')
                    
                    image.save(output_path, 'PNG')
                    return True
                else:
                    logger.warning(f"Failed to download image: {response.status}")
                    return False
        except Exception as e:
            logger.error(f"Error downloading image from {url}: {e}")
            return False
    
    async def process_pokemon(self, session: aiohttp.ClientSession, pokemon_id: int) -> Optional[dict]:
        """Process a single Pokémon: fetch data and download images."""
        pokemon_data = await self.fetch_pokemon_data(session, pokemon_id)
        
        if not pokemon_data:
            return None
        
        name = pokemon_data['name']
        sprites = pokemon_data['sprites']
        
        # Priority order for sprite selection (best quality, transparent)
        sprite_urls = {
            'official': sprites.get('other', {}).get('official-artwork', {}).get('front_default'),
            'home': sprites.get('other', {}).get('home', {}).get('front_default'),
            'default': sprites.get('front_default'),
            'shiny': sprites.get('front_shiny'),
        }
        
        metadata = {
            'id': pokemon_id,
            'name': name,
            'images': {}
        }
        
        # Download normal sprite
        if sprite_urls['official'] or sprite_urls['home']:
            url = sprite_urls['official'] or sprite_urls['home']
            output_path = self.output_dir / f"{pokemon_id:04d}_{name}.png"
            
            if await self.download_image(session, url, output_path):
                metadata['images']['normal'] = str(output_path)
                logger.info(f"✓ Downloaded {name} (#{pokemon_id})")
        
        # Download shiny sprite
        if sprite_urls['shiny']:
            output_path = self.output_dir / f"{pokemon_id:04d}_{name}_shiny.png"
            if await self.download_image(session, sprite_urls['shiny'], output_path):
                metadata['images']['shiny'] = str(output_path)
                logger.info(f"✓ Downloaded shiny {name} (#{pokemon_id})")
        
        return metadata if metadata['images'] else None
    
    async def download_all(self, start: int = 1, batch_size: int = 50):
        """Download all Pokémon images in batches."""
        logger.info(f"Starting download of {self.max_pokemon} Pokémon...")
        
        async with aiohttp.ClientSession() as session:
            for i in range(start, self.max_pokemon + 1, batch_size):
                batch_end = min(i + batch_size, self.max_pokemon + 1)
                logger.info(f"Processing batch {i}-{batch_end - 1}...")
                
                tasks = [
                    self.process_pokemon(session, pokemon_id)
                    for pokemon_id in range(i, batch_end)
                ]
                
                results = await asyncio.gather(*tasks)
                
                # Collect metadata
                for result in results:
                    if result:
                        self.metadata.append(result)
        
        # Save metadata
        metadata_path = self.output_dir.parent / "pokemon_metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=2)
        
        logger.info(f"✓ Download complete! {len(self.metadata)} Pokémon saved.")
        logger.info(f"✓ Metadata saved to {metadata_path}")


async def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Download Pokémon images from PokeAPI")
    parser.add_argument('--output', type=str, default='data/images', help='Output directory')
    parser.add_argument('--max', type=int, default=1025, help='Maximum Pokémon ID (default: 1025 for Gen 1-9)')
    parser.add_argument('--start', type=int, default=1, help='Starting Pokémon ID')
    parser.add_argument('--batch-size', type=int, default=50, help='Batch size for downloads')
    
    args = parser.parse_args()
    
    downloader = PokemonImageDownloader(
        output_dir=args.output,
        max_pokemon=args.max
    )
    
    await downloader.download_all(start=args.start, batch_size=args.batch_size)


if __name__ == "__main__":
    asyncio.run(main())
