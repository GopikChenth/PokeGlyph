#!/usr/bin/env python3
"""
Auto-run training script for RTX 3090
Run this on your college computer with the 3090 GPU
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import torch
from src.model.pokegen_model import VisionToASCIIModel
from src.data.dataset import PokemonASCIIDataset, create_dataloaders
from transformers import GPT2Tokenizer
import yaml
from tqdm import tqdm
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Trainer3090:
    def __init__(self, config_path):
        """Initialize trainer with config."""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Device: {self.device}")
        
        if torch.cuda.is_available():
            logger.info(f"GPU: {torch.cuda.get_device_name(0)}")
            logger.info(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
        
        self.setup_model()
        self.setup_data()
        self.setup_training()
    
    def setup_model(self):
        """Initialize model."""
        logger.info("Creating model...")
        try:
            self.model = VisionToASCIIModel(
                vision_model_name=self.config['model']['vision_encoder'],
                text_model_name=self.config['model']['text_decoder'],
                freeze_vision=self.config['model']['freeze_vision']
            ).to(self.device)
            
            # Enable gradient checkpointing if configured
            if self.config['training'].get('gradient_checkpointing', False):
                logger.info("Enabling gradient checkpointing...")
                if hasattr(self.model.vision_encoder, 'gradient_checkpointing_enable'):
                    self.model.vision_encoder.gradient_checkpointing_enable()
                if hasattr(self.model.text_decoder, 'gradient_checkpointing_enable'):
                    self.model.text_decoder.gradient_checkpointing_enable()
            
            total_params = sum(p.numel() for p in self.model.parameters())
            trainable_params = sum(p.numel() for p in self.model.parameters() if p.requires_grad)
            logger.info(f"Total parameters: {total_params:,}")
            logger.info(f"Trainable parameters: {trainable_params:,}")
        except Exception as e:
            logger.error(f"Error creating model: {e}")
            raise
    
    def setup_data(self):
        """Load datasets."""
        logger.info("Loading datasets...")
        try:
            self.tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
            self.tokenizer.pad_token = self.tokenizer.eos_token
            
            train_dataset = PokemonASCIIDataset(
                self.config['data']['train_path'],
                tokenizer=self.tokenizer,
                image_size=self.config['model']['image_size'],
                max_length=self.config['data']['max_ascii_length']
            )
            
            val_dataset = PokemonASCIIDataset(
                self.config['data']['val_path'],
                tokenizer=self.tokenizer,
                image_size=self.config['model']['image_size'],
                max_length=self.config['data']['max_ascii_length']
            )
            
            # Fix num_workers for Windows (use 0 to avoid multiprocessing issues)
            num_workers = self.config['training']['num_workers']
            if sys.platform == 'win32' and num_workers > 0:
                logger.warning(f"Windows detected: reducing num_workers from {num_workers} to 0 to avoid multiprocessing issues")
                num_workers = 0
            
            self.train_loader, self.val_loader = create_dataloaders(
                train_dataset,
                val_dataset,
                batch_size=self.config['training']['batch_size'],
                num_workers=num_workers
            )
            
            logger.info(f"Train batches: {len(self.train_loader)}")
            logger.info(f"Val batches: {len(self.val_loader)}")
        except Exception as e:
            logger.error(f"Error loading datasets: {e}")
            raise
    
    def setup_training(self):
        """Setup optimizer and scheduler."""
        self.optimizer = torch.optim.AdamW(
            [p for p in self.model.parameters() if p.requires_grad],
            lr=self.config['training']['learning_rate'],
            weight_decay=self.config['training']['weight_decay']
        )
        
        total_steps = len(self.train_loader) * self.config['training']['max_epochs']
        warmup_steps = int(total_steps * self.config['training']['warmup_ratio'])
        
        from transformers import get_linear_schedule_with_warmup
        self.scheduler = get_linear_schedule_with_warmup(
            self.optimizer,
            num_warmup_steps=warmup_steps,
            num_training_steps=total_steps
        )
        
        # Mixed precision scaler
        if self.config['training']['mixed_precision'] == 'fp16':
            from torch.amp import GradScaler
            self.scaler = GradScaler('cuda')
        else:
            self.scaler = None
        
        self.best_val_loss = float('inf')
        self.checkpoint_dir = Path(self.config['training']['checkpoint_dir'])
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    def train_epoch(self, epoch):
        """Train for one epoch."""
        self.model.train()
        total_loss = 0
        grad_accum_steps = self.config['training'].get('gradient_accumulation', 1)
        
        progress_bar = tqdm(self.train_loader, desc=f"Epoch {epoch+1}")
        
        for batch_idx, batch in enumerate(progress_bar):
            pixel_values = batch['image'].to(self.device)
            input_ids = batch['input_ids'].to(self.device)
            attention_mask = batch['attention_mask'].to(self.device)
            labels = input_ids.clone()
            
            # Forward pass with mixed precision
            if self.scaler:
                from torch.amp import autocast
                with autocast('cuda'):
                    outputs = self.model(
                        pixel_values=pixel_values,
                        input_ids=input_ids,
                        attention_mask=attention_mask,
                        labels=labels
                    )
                    loss = outputs['loss'] / grad_accum_steps  # Scale loss for accumulation
                
                self.scaler.scale(loss).backward()
                
                # Only step optimizer every grad_accum_steps
                if (batch_idx + 1) % grad_accum_steps == 0:
                    self.scaler.unscale_(self.optimizer)
                    torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                    self.scaler.step(self.optimizer)
                    self.scaler.update()
                    self.optimizer.zero_grad()
                    self.scheduler.step()
            else:
                outputs = self.model(
                    pixel_values=pixel_values,
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    labels=labels
                )
                loss = outputs['loss'] / grad_accum_steps
                loss.backward()
                
                if (batch_idx + 1) % grad_accum_steps == 0:
                    torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                    self.optimizer.step()
                    self.optimizer.zero_grad()
                    self.scheduler.step()
            
            total_loss += loss.item() * grad_accum_steps  # Unscale for logging
            progress_bar.set_postfix({'loss': f"{loss.item() * grad_accum_steps:.4f}"})
        
        return total_loss / len(self.train_loader)
    
    @torch.no_grad()
    def validate(self):
        """Validate the model."""
        self.model.eval()
        total_loss = 0
        
        for batch in tqdm(self.val_loader, desc="Validation"):
            pixel_values = batch['image'].to(self.device)
            input_ids = batch['input_ids'].to(self.device)
            attention_mask = batch['attention_mask'].to(self.device)
            labels = input_ids.clone()
            
            outputs = self.model(
                pixel_values=pixel_values,
                input_ids=input_ids,
                attention_mask=attention_mask,
                labels=labels
            )
            
            total_loss += outputs['loss'].item()
        
        return total_loss / len(self.val_loader)
    
    def save_checkpoint(self, epoch, train_loss, val_loss, is_best=False):
        """Save model checkpoint."""
        checkpoint = {
            'epoch': epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'scheduler_state_dict': self.scheduler.state_dict(),
            'train_loss': train_loss,
            'val_loss': val_loss,
            'config': self.config
        }
        
        # Save regular checkpoint
        if (epoch + 1) % self.config['training']['save_every_n_epochs'] == 0:
            path = self.checkpoint_dir / f'checkpoint_epoch_{epoch+1}.pt'
            torch.save(checkpoint, path)
            logger.info(f"Saved checkpoint: {path}")
        
        # Save best model
        if is_best:
            path = self.checkpoint_dir / 'best_model_3090.pt'
            torch.save(checkpoint, path)
            logger.info(f"Saved best model: {path}")
    
    def train(self):
        """Main training loop."""
        logger.info("Starting training...")
        logger.info(f"Total epochs: {self.config['training']['max_epochs']}")
        
        for epoch in range(self.config['training']['max_epochs']):
            logger.info(f"\n{'='*60}")
            logger.info(f"Epoch {epoch + 1}/{self.config['training']['max_epochs']}")
            logger.info(f"{'='*60}")
            
            # Train
            train_loss = self.train_epoch(epoch)
            logger.info(f"Train Loss: {train_loss:.4f}")
            
            # Validate
            val_loss = self.validate()
            logger.info(f"Val Loss: {val_loss:.4f}")
            
            # Save checkpoint
            is_best = val_loss < self.best_val_loss
            if is_best:
                self.best_val_loss = val_loss
                logger.info(f"New best validation loss: {val_loss:.4f}")
            
            self.save_checkpoint(epoch, train_loss, val_loss, is_best)
            
            # Print GPU memory usage
            if torch.cuda.is_available():
                allocated = torch.cuda.memory_allocated(0) / 1e9
                reserved = torch.cuda.memory_reserved(0) / 1e9
                logger.info(f"GPU Memory: {allocated:.2f}GB allocated, {reserved:.2f}GB reserved")
        
        logger.info("\n" + "="*60)
        logger.info("Training complete!")
        logger.info(f"Best validation loss: {self.best_val_loss:.4f}")
        logger.info("="*60)


def main():
    """Main entry point."""
    try:
        config_path = Path(__file__).parent / 'train_config_3090.yaml'
        
        if not config_path.exists():
            logger.error(f"Config file not found: {config_path}")
            logger.error(f"Make sure you're running from the 3090/ directory")
            sys.exit(1)
        
        # Check if data directory exists
        data_dir = Path(__file__).parent.parent / 'data'
        if not data_dir.exists():
            logger.error(f"Data directory not found: {data_dir}")
            logger.error("Make sure you copied the data/ folder from your home computer")
            sys.exit(1)
        
        logger.info("="*60)
        logger.info("PokéGlyph Heavy Model Training (RTX 3090)")
        logger.info("="*60)
        
        trainer = Trainer3090(config_path)
        trainer.train()
        
        logger.info("\n" + "="*60)
        logger.info("SUCCESS! Training completed without errors.")
        logger.info(f"Copy models/checkpoints/best_model_3090.pt back to your home computer")
        logger.info("="*60)
        
    except KeyboardInterrupt:
        logger.warning("\nTraining interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"\n{'='*60}")
        logger.error(f"TRAINING FAILED: {e}")
        logger.error(f"{'='*60}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
