"""
Utility functions for working with PokeAPI.
"""
import aiohttp
import logging
from typing import Optional, Dict
from pathlib import Path
from PIL import Image
import io

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PokeAPIClient:
    """Client for interacting with PokeAPI."""
    
    BASE_URL = "https://pokeapi.co/api/v2"
    
    def __init__(self):
        """Initialize PokeAPI client."""
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def get_pokemon(self, name_or_id: str | int) -> Optional[Dict]:
        """
        Get Pokémon data by name or ID.
        
        Args:
            name_or_id: Pokémon name or Pokédex number
            
        Returns:
            Pokémon data dict or None if not found
        """
        if not self.session:
            raise RuntimeError("PokeAPIClient must be used as async context manager")
        
        try:
            url = f"{self.BASE_URL}/pokemon/{str(name_or_id).lower()}"
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.warning(f"Pokémon {name_or_id} not found")
                    return None
        except Exception as e:
            logger.error(f"Error fetching Pokémon {name_or_id}: {e}")
            return None
    
    async def get_pokemon_species(self, name_or_id: str | int) -> Optional[Dict]:
        """
        Get Pokémon species data.
        
        Args:
            name_or_id: Pokémon name or Pokédex number
            
        Returns:
            Species data dict or None if not found
        """
        if not self.session:
            raise RuntimeError("PokeAPIClient must be used as async context manager")
        
        try:
            url = f"{self.BASE_URL}/pokemon-species/{str(name_or_id).lower()}"
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return None
        except Exception as e:
            logger.error(f"Error fetching species {name_or_id}: {e}")
            return None
    
    async def download_sprite(self, 
                             name_or_id: str | int, 
                             shiny: bool = False) -> Optional[Image.Image]:
        """
        Download Pokémon sprite image.
        
        Args:
            name_or_id: Pokémon name or ID
            shiny: Whether to get shiny variant
            
        Returns:
            PIL Image or None if failed
        """
        if not self.session:
            raise RuntimeError("PokeAPIClient must be used as async context manager")
        
        pokemon_data = await self.get_pokemon(name_or_id)
        
        if not pokemon_data:
            return None
        
        # Get sprite URL (prioritize high-quality transparent sprites)
        sprites = pokemon_data['sprites']
        
        if shiny:
            url = (sprites.get('other', {}).get('official-artwork', {}).get('front_shiny') or
                   sprites.get('other', {}).get('home', {}).get('front_shiny') or
                   sprites.get('front_shiny'))
        else:
            url = (sprites.get('other', {}).get('official-artwork', {}).get('front_default') or
                   sprites.get('other', {}).get('home', {}).get('front_default') or
                   sprites.get('front_default'))
        
        if not url:
            logger.warning(f"No sprite URL found for {name_or_id}")
            return None
        
        # Download image
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    image_data = await response.read()
                    image = Image.open(io.BytesIO(image_data))
                    
                    # Convert to RGBA for transparency
                    if image.mode != 'RGBA':
                        image = image.convert('RGBA')
                    
                    return image
                else:
                    logger.warning(f"Failed to download sprite: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error downloading sprite: {e}")
            return None
    
    def get_pokemon_forms(self, pokemon_data: Dict) -> list[str]:
        """
        Get list of available forms for a Pokémon.
        
        Args:
            pokemon_data: Pokémon data from API
            
        Returns:
            List of form names
        """
        forms = []
        
        if 'forms' in pokemon_data:
            for form in pokemon_data['forms']:
                forms.append(form['name'])
        
        return forms


# Synchronous wrapper functions for convenience
def get_pokemon_sync(name_or_id: str | int) -> Optional[Dict]:
    """Synchronous wrapper to get Pokémon data."""
    import asyncio
    
    async def _get():
        async with PokeAPIClient() as client:
            return await client.get_pokemon(name_or_id)
    
    return asyncio.run(_get())


def download_sprite_sync(name_or_id: str | int, shiny: bool = False) -> Optional[Image.Image]:
    """Synchronous wrapper to download sprite."""
    import asyncio
    
    async def _download():
        async with PokeAPIClient() as client:
            return await client.download_sprite(name_or_id, shiny)
    
    return asyncio.run(_download())
