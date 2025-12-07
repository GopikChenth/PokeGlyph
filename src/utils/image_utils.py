"""
Image preprocessing utilities.
"""
import numpy as np
from PIL import Image, ImageOps
from typing import Tuple, Optional
import cv2


def remove_background(image: Image.Image, threshold: int = 10) -> Image.Image:
    """
    Remove white/transparent background from image.
    
    Args:
        image: Input PIL Image
        threshold: Color threshold for background detection
        
    Returns:
        Image with background removed
    """
    # Convert to RGBA if not already
    if image.mode != 'RGBA':
        image = image.convert('RGBA')
    
    # Convert to numpy array
    img_array = np.array(image)
    
    # If image already has transparency, use it
    if img_array.shape[2] == 4:
        alpha = img_array[:, :, 3]
        
        # If already has good alpha channel, return as is
        if np.sum(alpha < 255) > 0:
            return image
    
    # Create mask for white/light background
    rgb = img_array[:, :, :3]
    white_mask = np.all(rgb > (255 - threshold), axis=2)
    
    # Set alpha channel
    alpha = np.ones(img_array.shape[:2], dtype=np.uint8) * 255
    alpha[white_mask] = 0
    
    # Apply alpha channel
    img_array[:, :, 3] = alpha
    
    return Image.fromarray(img_array, 'RGBA')


def remove_background_rembg(image: Image.Image) -> Image.Image:
    """
    Remove background using rembg (U²-Net model).
    More accurate but slower than simple threshold.
    
    Args:
        image: Input PIL Image
        
    Returns:
        Image with background removed
    """
    try:
        from rembg import remove
        return remove(image)
    except ImportError:
        # Fallback to simple removal
        return remove_background(image)


def resize_with_padding(image: Image.Image, 
                       target_size: Tuple[int, int],
                       padding_color: Tuple[int, int, int, int] = (0, 0, 0, 0)) -> Image.Image:
    """
    Resize image while maintaining aspect ratio, adding padding if needed.
    
    Args:
        image: Input PIL Image
        target_size: Target (width, height)
        padding_color: RGBA color for padding
        
    Returns:
        Resized and padded image
    """
    # Calculate scaling factor to fit within target size
    width_ratio = target_size[0] / image.width
    height_ratio = target_size[1] / image.height
    scale_factor = min(width_ratio, height_ratio)
    
    # Calculate new size
    new_width = int(image.width * scale_factor)
    new_height = int(image.height * scale_factor)
    
    # Resize image
    resized = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Create new image with padding
    result = Image.new('RGBA', target_size, padding_color)
    
    # Calculate position to paste (center)
    paste_x = (target_size[0] - new_width) // 2
    paste_y = (target_size[1] - new_height) // 2
    
    # Paste resized image onto padded background
    result.paste(resized, (paste_x, paste_y), resized)
    
    return result


def crop_to_content(image: Image.Image, padding: int = 5) -> Image.Image:
    """
    Crop image to content bounding box (remove excess transparent space).
    
    Args:
        image: Input PIL Image
        padding: Padding to add around content
        
    Returns:
        Cropped image
    """
    # Convert to RGBA
    if image.mode != 'RGBA':
        image = image.convert('RGBA')
    
    # Get alpha channel
    alpha = np.array(image)[:, :, 3]
    
    # Find non-transparent pixels
    rows = np.any(alpha > 0, axis=1)
    cols = np.any(alpha > 0, axis=0)
    
    if not np.any(rows) or not np.any(cols):
        # Image is completely transparent
        return image
    
    # Find bounding box
    y_min, y_max = np.where(rows)[0][[0, -1]]
    x_min, x_max = np.where(cols)[0][[0, -1]]
    
    # Add padding
    x_min = max(0, x_min - padding)
    y_min = max(0, y_min - padding)
    x_max = min(image.width, x_max + padding + 1)
    y_max = min(image.height, y_max + padding + 1)
    
    # Crop
    return image.crop((x_min, y_min, x_max, y_max))


def preprocess_pokemon_image(image: Image.Image,
                            target_size: Tuple[int, int] = (224, 224),
                            remove_bg: bool = True,
                            crop: bool = True) -> Image.Image:
    """
    Complete preprocessing pipeline for Pokémon images.
    
    Args:
        image: Input PIL Image
        target_size: Target size for model input
        remove_bg: Whether to remove background
        crop: Whether to crop to content
        
    Returns:
        Preprocessed image
    """
    # Remove background if requested
    if remove_bg and image.mode != 'RGBA':
        image = remove_background(image)
    
    # Crop to content if requested
    if crop:
        image = crop_to_content(image)
    
    # Resize with padding
    image = resize_with_padding(image, target_size)
    
    return image


def image_to_tensor(image: Image.Image, normalize: bool = True) -> np.ndarray:
    """
    Convert PIL Image to tensor format for model input.
    
    Args:
        image: Input PIL Image
        normalize: Whether to normalize to [0, 1]
        
    Returns:
        Numpy array in (C, H, W) format
    """
    # Convert to RGB (remove alpha channel for model input)
    if image.mode == 'RGBA':
        # Create white background
        background = Image.new('RGB', image.size, (255, 255, 255))
        background.paste(image, mask=image.split()[3])
        image = background
    elif image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Convert to numpy array
    img_array = np.array(image)
    
    # Normalize if requested
    if normalize:
        img_array = img_array.astype(np.float32) / 255.0
    
    # Convert from (H, W, C) to (C, H, W)
    img_array = np.transpose(img_array, (2, 0, 1))
    
    return img_array


def augment_color(image: Image.Image, 
                 hue_shift: float = 0.0,
                 saturation_factor: float = 1.0,
                 brightness_factor: float = 1.0) -> Image.Image:
    """
    Apply color augmentation for shiny variants or data augmentation.
    
    Args:
        image: Input PIL Image
        hue_shift: Hue shift in range [-180, 180]
        saturation_factor: Saturation multiplier
        brightness_factor: Brightness multiplier
        
    Returns:
        Augmented image
    """
    # Convert to HSV for color manipulation
    if image.mode != 'RGB':
        rgb_image = image.convert('RGB')
    else:
        rgb_image = image
    
    # Convert to numpy array
    img_array = np.array(rgb_image)
    
    # Convert to HSV
    hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV).astype(np.float32)
    
    # Apply transformations
    hsv[:, :, 0] = (hsv[:, :, 0] + hue_shift) % 180  # Hue
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * saturation_factor, 0, 255)  # Saturation
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * brightness_factor, 0, 255)  # Value
    
    # Convert back to RGB
    rgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    
    result = Image.fromarray(rgb, 'RGB')
    
    # Restore alpha channel if original had one
    if image.mode == 'RGBA':
        result.putalpha(image.split()[3])
    
    return result
