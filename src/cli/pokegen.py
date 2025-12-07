"""
CLI tool for generating Pokémon ASCII art.
Usage: pokegen <pokemon_name_or_image> [options]
"""
import typer
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich import print as rprint
import sys

from ..inference.generator import create_generator

app = typer.Typer(
    name="pokegen",
    help="🎮 Generate pokescript-style ASCII art from Pokémon images",
    add_completion=False
)

console = Console()


@app.command()
def generate(
    input: str = typer.Argument(..., help="Pokémon name or path to image file"),
    output: str = typer.Option(None, "--output", "-o", help="Output file path"),
    shiny: bool = typer.Option(False, "--shiny", "-s", help="Generate shiny variant"),
    model: str = typer.Option(
        "models/checkpoints/best_model.pt",
        "--model", "-m",
        help="Path to trained model checkpoint"
    ),
    temperature: float = typer.Option(0.7, "--temp", "-t", help="Sampling temperature"),
    max_length: int = typer.Option(1024, "--max-length", "-l", help="Maximum generation length"),
    no_display: bool = typer.Option(False, "--no-display", help="Don't display in terminal"),
):
    """
    Generate ASCII art from a Pokémon name or image.
    
    Examples:
        pokegen pikachu
        pokegen charizard --shiny
        pokegen --img my_pokemon.png
        pokegen eevee -o eevee.txt
    """
    try:
        # Check if model exists
        model_path = Path(model)
        if not model_path.exists():
            console.print(f"[red]Error:[/red] Model not found at {model_path}")
            console.print("[yellow]Tip:[/yellow] Train the model first using: python src/train.py --config configs/train_config.yaml")
            sys.exit(1)
        
        # Create generator
        with console.status(f"[bold green]Loading model..."):
            generator = create_generator(str(model_path))
        
        # Check if input is a file or Pokémon name
        input_path = Path(input)
        is_file = input_path.exists()
        
        if is_file:
            console.print(f"[cyan]Generating ASCII art from image:[/cyan] {input}")
            ascii_art = generator.generate_from_image(
                input,
                temperature=temperature,
                max_length=max_length
            )
        else:
            shiny_text = " (shiny)" if shiny else ""
            console.print(f"[cyan]Generating ASCII art for:[/cyan] {input.capitalize()}{shiny_text}")
            ascii_art = generator.generate_from_name(
                input,
                shiny=shiny,
                temperature=temperature,
                max_length=max_length
            )
        
        if ascii_art is None:
            console.print(f"[red]Error:[/red] Failed to generate ASCII art")
            sys.exit(1)
        
        # Display in terminal
        if not no_display:
            console.print("\n")
            console.print(Panel(
                ascii_art,
                title=f"[bold]{input.capitalize() if not is_file else 'Custom Image'}[/bold]",
                border_style="green"
            ))
        
        # Save to file if output specified
        if output:
            output_path = Path(output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(ascii_art)
            
            console.print(f"[green]✓[/green] Saved to {output_path}")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Generation cancelled[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


@app.command()
def batch(
    input_file: str = typer.Argument(..., help="Text file with list of Pokémon names (one per line)"),
    output_dir: str = typer.Option("output", "--output", "-o", help="Output directory"),
    model: str = typer.Option(
        "models/checkpoints/best_model.pt",
        "--model", "-m",
        help="Path to trained model checkpoint"
    ),
    shiny: bool = typer.Option(False, "--shiny", "-s", help="Generate shiny variants"),
):
    """
    Generate ASCII art for multiple Pokémon from a list.
    
    Example:
        pokegen batch pokemon_list.txt -o output/
    """
    try:
        # Load Pokémon names
        with open(input_file, 'r') as f:
            pokemon_names = [line.strip() for line in f if line.strip()]
        
        console.print(f"[cyan]Processing {len(pokemon_names)} Pokémon...[/cyan]")
        
        # Create generator
        generator = create_generator(model)
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Generate for each Pokémon
        for i, name in enumerate(pokemon_names, 1):
            console.print(f"[{i}/{len(pokemon_names)}] Generating {name}...")
            
            ascii_art = generator.generate_from_name(name, shiny=shiny)
            
            if ascii_art:
                # Save to file
                suffix = "_shiny" if shiny else ""
                output_file = output_path / f"{name}{suffix}.txt"
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(ascii_art)
                
                console.print(f"  [green]✓[/green] Saved to {output_file}")
            else:
                console.print(f"  [red]✗[/red] Failed to generate {name}")
        
        console.print(f"\n[green]✓[/green] Batch generation complete!")
        
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        sys.exit(1)


@app.command()
def info():
    """
    Display information about the PokéGlyph project.
    """
    info_text = """
    [bold cyan]PokéASCII-Gen[/bold cyan] — Vision-to-ASCII Pokémon Sprite Generator
    
    [yellow]Description:[/yellow]
    Generate beautiful pokescript-style ASCII art from Pokémon names or images
    using a fine-tuned Vision-to-Text model.
    
    [yellow]Features:[/yellow]
    • 🎨 Generate ASCII art from Pokémon names
    • 🖼️  Generate from custom images
    • ✨ Support for shiny variants
    • 🌈 24-bit ANSI colors
    • 💻 Optimized for 4GB VRAM GPUs
    
    [yellow]Quick Start:[/yellow]
    1. Train the model:
       python src/train.py --config configs/train_config.yaml
    
    2. Generate ASCII art:
       pokegen pikachu
       pokegen charizard --shiny
       pokegen --img my_pokemon.png
    
    [yellow]Learn more:[/yellow]
    GitHub: https://github.com/yourusername/pokeglyph
    """
    
    console.print(Panel(info_text, border_style="cyan"))


@app.command()
def version():
    """Display version information."""
    console.print("[bold cyan]PokéGlyph v1.0.0[/bold cyan]")


def main():
    """Main entry point."""
    app()


if __name__ == "__main__":
    main()
