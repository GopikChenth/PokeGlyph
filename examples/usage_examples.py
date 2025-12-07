"""
Example usage of PokéGlyph API.
"""
import asyncio
from pathlib import Path

# Example 1: Basic generation
def example_basic():
    """Basic ASCII generation from Pokémon name."""
    from src.inference.generator import create_generator
    
    # Load model
    generator = create_generator("models/checkpoints/best_model.pt")
    
    # Generate ASCII art
    ascii_art = generator.generate_from_name("pikachu")
    print(ascii_art)


# Example 2: Shiny variant
def example_shiny():
    """Generate shiny variant."""
    from src.inference.generator import create_generator
    
    generator = create_generator("models/checkpoints/best_model.pt")
    
    # Generate shiny Charizard
    ascii_art = generator.generate_from_name("charizard", shiny=True)
    print(ascii_art)


# Example 3: From custom image
def example_custom_image():
    """Generate from custom image."""
    from src.inference.generator import create_generator
    from PIL import Image
    
    generator = create_generator("models/checkpoints/best_model.pt")
    
    # Load your custom image
    image = Image.open("path/to/your/pokemon.png")
    
    # Generate ASCII art
    ascii_art = generator.generate_from_image(image)
    print(ascii_art)


# Example 4: Batch generation
def example_batch():
    """Generate for multiple Pokémon."""
    from src.inference.generator import create_generator
    
    generator = create_generator("models/checkpoints/best_model.pt")
    
    pokemon_list = ["pikachu", "charizard", "mewtwo", "eevee"]
    
    for name in pokemon_list:
        print(f"\nGenerating {name}...")
        ascii_art = generator.generate_from_name(name)
        
        # Save to file
        output_path = f"output/{name}.txt"
        Path(output_path).parent.mkdir(exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(ascii_art)
        
        print(f"Saved to {output_path}")


# Example 5: Custom generation parameters
def example_custom_params():
    """Generate with custom parameters."""
    from src.inference.generator import create_generator
    
    generator = create_generator("models/checkpoints/best_model.pt")
    
    # More creative output
    ascii_art = generator.generate_from_name(
        "mewtwo",
        temperature=0.9,  # Higher = more creative
        top_p=0.95,
        max_length=1024
    )
    print(ascii_art)


# Example 6: Using PokeAPI directly
async def example_pokeapi():
    """Download sprite directly from PokeAPI."""
    from src.utils.pokeapi import PokeAPIClient
    
    async with PokeAPIClient() as client:
        # Get Pokémon data
        pokemon = await client.get_pokemon("pikachu")
        print(f"Name: {pokemon['name']}")
        print(f"Height: {pokemon['height']}")
        print(f"Weight: {pokemon['weight']}")
        
        # Download sprite
        sprite = await client.download_sprite("pikachu", shiny=False)
        if sprite:
            sprite.save("pikachu.png")
            print("Sprite saved!")


# Example 7: Image preprocessing
def example_preprocessing():
    """Preprocess image before generation."""
    from PIL import Image
    from src.utils.image_utils import (
        preprocess_pokemon_image,
        remove_background,
        crop_to_content
    )
    
    # Load image
    image = Image.open("pokemon.png")
    
    # Remove background
    image = remove_background(image)
    
    # Crop to content
    image = crop_to_content(image)
    
    # Preprocess for model
    image = preprocess_pokemon_image(image, target_size=(224, 224))
    
    # Save preprocessed image
    image.save("preprocessed.png")


# Example 8: Training
def example_training():
    """Train the model."""
    import yaml
    from src.train import Trainer
    
    # Load config
    with open("configs/train_config.yaml", 'r') as f:
        config = yaml.safe_load(f)
    
    # Create trainer
    trainer = Trainer(config)
    
    # Train
    trainer.train()


# Example 9: Custom dataset
def example_custom_dataset():
    """Create custom dataset."""
    from src.data.dataset import PokemonASCIIDataset
    from torch.utils.data import DataLoader
    from transformers import GPT2Tokenizer
    
    # Load tokenizer
    tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
    tokenizer.pad_token = tokenizer.eos_token
    
    # Create dataset
    dataset = PokemonASCIIDataset(
        "data/dataset_train.jsonl",
        tokenizer=tokenizer
    )
    
    # Create dataloader
    dataloader = DataLoader(dataset, batch_size=8, shuffle=True)
    
    # Iterate
    for batch in dataloader:
        print(f"Batch size: {batch['image'].shape[0]}")
        print(f"Image shape: {batch['image'].shape}")
        print(f"Text: {batch['ascii_text'][0][:100]}...")
        break


# Example 10: Model loading and saving
def example_model_io():
    """Load and save model."""
    from src.model.pokegen_model import VisionToASCIIModel
    
    # Create model
    model = VisionToASCIIModel(
        vision_model_name="google/vit-base-patch16-224-in21k",
        text_model_name="gpt2",
        freeze_vision=True
    )
    
    # Save model
    model.save_pretrained("my_model")
    
    # Load model
    loaded_model = VisionToASCIIModel.from_pretrained(
        "my_model",
        vision_model_name="google/vit-base-patch16-224-in21k",
        text_model_name="gpt2"
    )


if __name__ == "__main__":
    print("PokéGlyph API Examples")
    print("=" * 60)
    print("Uncomment the example you want to run:\n")
    
    # Uncomment to run:
    # example_basic()
    # example_shiny()
    # example_custom_image()
    # example_batch()
    # example_custom_params()
    # asyncio.run(example_pokeapi())
    # example_preprocessing()
    # example_training()
    # example_custom_dataset()
    # example_model_io()
    
    print("Edit this file to uncomment and run examples!")
