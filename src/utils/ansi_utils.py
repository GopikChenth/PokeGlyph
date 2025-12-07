"""
ANSI color utilities for terminal output.
"""
import re
from typing import Tuple, List


def rgb_to_ansi(r: int, g: int, b: int) -> str:
    """
    Convert RGB color to ANSI 24-bit color escape sequence.
    
    Args:
        r: Red component (0-255)
        g: Green component (0-255)
        b: Blue component (0-255)
        
    Returns:
        ANSI escape sequence string
    """
    return f"\033[38;2;{r};{g};{b}m"


def ansi_reset() -> str:
    """Get ANSI reset sequence."""
    return "\033[0m"


def ansi_bg_rgb(r: int, g: int, b: int) -> str:
    """
    Convert RGB color to ANSI background color escape sequence.
    
    Args:
        r: Red component (0-255)
        g: Green component (0-255)
        b: Blue component (0-255)
        
    Returns:
        ANSI escape sequence string
    """
    return f"\033[48;2;{r};{g};{b}m"


def strip_ansi(text: str) -> str:
    """
    Remove ANSI escape sequences from text.
    
    Args:
        text: Text with ANSI codes
        
    Returns:
        Plain text without ANSI codes
    """
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)


def get_ansi_colors(text: str) -> List[Tuple[int, int, int]]:
    """
    Extract RGB colors from ANSI colored text.
    
    Args:
        text: Text with ANSI color codes
        
    Returns:
        List of (r, g, b) tuples
    """
    colors = []
    
    # Pattern for 24-bit RGB colors
    pattern = r'\033\[38;2;(\d+);(\d+);(\d+)m'
    
    for match in re.finditer(pattern, text):
        r, g, b = int(match.group(1)), int(match.group(2)), int(match.group(3))
        colors.append((r, g, b))
    
    return colors


def colorize_text(text: str, r: int, g: int, b: int) -> str:
    """
    Add ANSI color to text.
    
    Args:
        text: Text to colorize
        r: Red component (0-255)
        g: Green component (0-255)
        b: Blue component (0-255)
        
    Returns:
        Colored text with ANSI codes
    """
    return f"{rgb_to_ansi(r, g, b)}{text}{ansi_reset()}"


def get_text_width(text: str) -> int:
    """
    Get display width of text (excluding ANSI codes).
    
    Args:
        text: Text with or without ANSI codes
        
    Returns:
        Display width in characters
    """
    plain_text = strip_ansi(text)
    return len(plain_text)


def format_ascii_art(ascii_art: str, center_width: Optional[int] = None) -> str:
    """
    Format ASCII art with proper spacing and centering.
    
    Args:
        ascii_art: ASCII art text
        center_width: Width to center within (None for no centering)
        
    Returns:
        Formatted ASCII art
    """
    lines = ascii_art.split('\n')
    
    if center_width:
        formatted_lines = []
        for line in lines:
            line_width = get_text_width(line)
            if line_width < center_width:
                padding = (center_width - line_width) // 2
                formatted_lines.append(' ' * padding + line)
            else:
                formatted_lines.append(line)
        return '\n'.join(formatted_lines)
    
    return ascii_art


# Common Unicode block characters used in pokescript
UNICODE_BLOCKS = {
    'full': '█',
    'dark_shade': '▓',
    'medium_shade': '▒',
    'light_shade': '░',
    'upper_half': '▀',
    'lower_half': '▄',
    'left_half': '▌',
    'right_half': '▐',
}


def validate_terminal_support() -> bool:
    """
    Check if terminal supports 24-bit color.
    
    Returns:
        True if 24-bit color is supported
    """
    import os
    
    # Check COLORTERM environment variable
    colorterm = os.environ.get('COLORTERM', '')
    if 'truecolor' in colorterm or '24bit' in colorterm:
        return True
    
    # Check TERM environment variable
    term = os.environ.get('TERM', '')
    if 'truecolor' in term or '24bit' in term:
        return True
    
    # Windows Terminal and modern terminals usually support it
    return True  # Assume support by default


def create_color_gradient(start_rgb: Tuple[int, int, int],
                         end_rgb: Tuple[int, int, int],
                         steps: int) -> List[Tuple[int, int, int]]:
    """
    Create a color gradient between two RGB colors.
    
    Args:
        start_rgb: Starting RGB color
        end_rgb: Ending RGB color
        steps: Number of steps in gradient
        
    Returns:
        List of RGB tuples
    """
    gradient = []
    
    for i in range(steps):
        ratio = i / (steps - 1) if steps > 1 else 0
        
        r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * ratio)
        g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * ratio)
        b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * ratio)
        
        gradient.append((r, g, b))
    
    return gradient
