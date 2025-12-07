"""
Vision-to-ASCII model architecture.
Combines Vision Transformer encoder with GPT-2 text decoder.
"""
import torch
import torch.nn as nn
from typing import Optional, Dict
from transformers import (
    ViTModel, ViTConfig,
    GPT2LMHeadModel, GPT2Config,
    GPT2Tokenizer
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VisionToASCIIModel(nn.Module):
    """
    Vision-to-ASCII model that generates pokescript-style ASCII art.
    
    Architecture:
        1. Vision Encoder (ViT): Extracts visual features from Pokémon images
        2. Projection Layer: Maps vision embeddings to text embedding space
        3. Text Decoder (GPT-2): Generates ASCII art character by character
    """
    
    def __init__(self,
                 vision_model_name: str = "google/vit-base-patch16-224-in21k",
                 text_model_name: str = "gpt2",
                 freeze_vision: bool = True,
                 projection_dim: Optional[int] = None):
        """
        Initialize the model.
        
        Args:
            vision_model_name: HuggingFace model name for vision encoder
            text_model_name: HuggingFace model name for text decoder
            freeze_vision: Whether to freeze vision encoder weights
            projection_dim: Dimension of projection layer (None = use text model dim)
        """
        super().__init__()
        
        # Load vision encoder (ViT)
        logger.info(f"Loading vision encoder: {vision_model_name}")
        self.vision_encoder = ViTModel.from_pretrained(vision_model_name)
        self.vision_hidden_size = self.vision_encoder.config.hidden_size
        
        # Freeze vision encoder if requested
        if freeze_vision:
            logger.info("Freezing vision encoder weights")
            for param in self.vision_encoder.parameters():
                param.requires_grad = False
        
        # Load text decoder (GPT-2)
        logger.info(f"Loading text decoder: {text_model_name}")
        # Reduce max position embeddings to account for vision prefix
        config = GPT2Config.from_pretrained(text_model_name)
        config.n_positions = 512  # Reduce from 1024 to leave room for vision embeddings
        self.text_decoder = GPT2LMHeadModel.from_pretrained(text_model_name, config=config, ignore_mismatched_sizes=True)
        self.text_hidden_size = self.text_decoder.config.hidden_size
        
        # Projection layer to map vision embeddings to text space
        if projection_dim is None:
            projection_dim = self.text_hidden_size
        
        self.projection = nn.Sequential(
            nn.Linear(self.vision_hidden_size, projection_dim),
            nn.LayerNorm(projection_dim),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(projection_dim, self.text_hidden_size)
        )
        
        # Initialize projection weights
        self._init_projection_weights()
        
        logger.info(f"Model initialized - Vision: {self.vision_hidden_size}d, "
                   f"Text: {self.text_hidden_size}d, Projection: {projection_dim}d")
    
    def _init_projection_weights(self):
        """Initialize projection layer weights."""
        for module in self.projection.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
    
    def encode_image(self, pixel_values: torch.Tensor) -> torch.Tensor:
        """
        Encode image with vision encoder.
        
        Args:
            pixel_values: Image tensor of shape (batch_size, 3, H, W)
            
        Returns:
            Vision embeddings of shape (batch_size, hidden_size)
        """
        # Get vision encoder outputs
        outputs = self.vision_encoder(pixel_values=pixel_values)
        
        # Use [CLS] token embedding (first token)
        vision_embeds = outputs.last_hidden_state[:, 0, :]
        
        return vision_embeds
    
    def project_to_text_space(self, vision_embeds: torch.Tensor) -> torch.Tensor:
        """
        Project vision embeddings to text embedding space.
        
        Args:
            vision_embeds: Vision embeddings of shape (batch_size, vision_hidden_size)
            
        Returns:
            Text space embeddings of shape (batch_size, text_hidden_size)
        """
        return self.projection(vision_embeds)
    
    def forward(self,
                pixel_values: torch.Tensor,
                input_ids: Optional[torch.Tensor] = None,
                attention_mask: Optional[torch.Tensor] = None,
                labels: Optional[torch.Tensor] = None) -> Dict[str, torch.Tensor]:
        """
        Forward pass.
        
        Args:
            pixel_values: Image tensor (batch_size, 3, H, W)
            input_ids: Text token IDs (batch_size, seq_len)
            attention_mask: Attention mask (batch_size, seq_len)
            labels: Target labels for training (batch_size, seq_len)
            
        Returns:
            Dictionary with 'loss', 'logits', 'vision_embeds', 'text_embeds'
        """
        # Encode image
        vision_embeds = self.encode_image(pixel_values)
        
        # Project to text space
        text_embeds = self.project_to_text_space(vision_embeds)
        
        # Expand to sequence dimension (batch_size, 1, hidden_size)
        text_embeds = text_embeds.unsqueeze(1)
        
        if input_ids is not None:
            # Get text embeddings from decoder
            inputs_embeds = self.text_decoder.transformer.wte(input_ids)
            
            # Concatenate vision embeddings with text embeddings
            # Vision embedding acts as conditioning/prefix
            inputs_embeds = torch.cat([text_embeds, inputs_embeds], dim=1)
            
            # Adjust attention mask
            if attention_mask is not None:
                # Add attention for vision embedding
                vision_attention = torch.ones(
                    attention_mask.shape[0], 1,
                    dtype=attention_mask.dtype,
                    device=attention_mask.device
                )
                attention_mask = torch.cat([vision_attention, attention_mask], dim=1)
            
            # Adjust labels for vision token
            if labels is not None:
                # Add -100 (ignore) for vision token position
                ignore_token = torch.full(
                    (labels.shape[0], 1),
                    -100,
                    dtype=labels.dtype,
                    device=labels.device
                )
                labels = torch.cat([ignore_token, labels], dim=1)
            
            # Forward through decoder
            outputs = self.text_decoder(
                inputs_embeds=inputs_embeds,
                attention_mask=attention_mask,
                labels=labels
            )
            
            return {
                'loss': outputs.loss if labels is not None else None,
                'logits': outputs.logits,
                'vision_embeds': vision_embeds,
                'text_embeds': text_embeds
            }
        else:
            # Inference mode - just return embeddings
            return {
                'vision_embeds': vision_embeds,
                'text_embeds': text_embeds
            }
    
    def generate(self,
                 pixel_values: torch.Tensor,
                 max_length: int = 1024,
                 num_beams: int = 1,
                 temperature: float = 0.7,
                 top_p: float = 0.9,
                 do_sample: bool = True) -> torch.Tensor:
        """
        Generate ASCII art from image.
        
        Args:
            pixel_values: Image tensor (batch_size, 3, H, W)
            max_length: Maximum generation length
            num_beams: Number of beams for beam search
            temperature: Sampling temperature
            top_p: Top-p (nucleus) sampling parameter
            do_sample: Whether to use sampling
            
        Returns:
            Generated token IDs (batch_size, seq_len)
        """
        # Encode image and get text embeddings
        vision_embeds = self.encode_image(pixel_values)
        text_embeds = self.project_to_text_space(vision_embeds)
        text_embeds = text_embeds.unsqueeze(1)
        
        # Generate using decoder
        outputs = self.text_decoder.generate(
            inputs_embeds=text_embeds,
            max_length=max_length,
            num_beams=num_beams,
            temperature=temperature,
            top_p=top_p,
            do_sample=do_sample,
            pad_token_id=self.text_decoder.config.eos_token_id,
            eos_token_id=self.text_decoder.config.eos_token_id
        )
        
        return outputs
    
    @property
    def device(self) -> torch.device:
        """Get model device."""
        return next(self.parameters()).device
    
    def save_pretrained(self, save_directory: str):
        """Save model weights."""
        import os
        os.makedirs(save_directory, exist_ok=True)
        
        # Save full model state
        torch.save({
            'vision_encoder': self.vision_encoder.state_dict(),
            'text_decoder': self.text_decoder.state_dict(),
            'projection': self.projection.state_dict(),
            'config': {
                'vision_hidden_size': self.vision_hidden_size,
                'text_hidden_size': self.text_hidden_size
            }
        }, os.path.join(save_directory, 'model.pt'))
        
        logger.info(f"Model saved to {save_directory}")
    
    @classmethod
    def from_pretrained(cls, load_directory: str, **kwargs):
        """Load model weights."""
        import os
        
        # Create model
        model = cls(**kwargs)
        
        # Load state dict
        checkpoint = torch.load(
            os.path.join(load_directory, 'model.pt'),
            map_location='cpu'
        )
        
        model.vision_encoder.load_state_dict(checkpoint['vision_encoder'])
        model.text_decoder.load_state_dict(checkpoint['text_decoder'])
        model.projection.load_state_dict(checkpoint['projection'])
        
        logger.info(f"Model loaded from {load_directory}")
        
        return model


def create_model(vision_model: str = "google/vit-base-patch16-224-in21k",
                text_model: str = "gpt2",
                freeze_vision: bool = True) -> VisionToASCIIModel:
    """
    Create a VisionToASCII model with specified configuration.
    
    Args:
        vision_model: Vision encoder model name
        text_model: Text decoder model name
        freeze_vision: Whether to freeze vision encoder
        
    Returns:
        Initialized model
    """
    model = VisionToASCIIModel(
        vision_model_name=vision_model,
        text_model_name=text_model,
        freeze_vision=freeze_vision
    )
    
    return model
