"""
Training script for VisionToASCII model.
Optimized for 4GB VRAM GPUs.
"""
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torch.cuda.amp import autocast, GradScaler
from transformers import GPT2Tokenizer, get_linear_schedule_with_warmup
from pathlib import Path
import logging
import yaml
from tqdm import tqdm
from typing import Optional
import wandb
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.model.pokegen_model import VisionToASCIIModel, create_model
from src.data.dataset import create_dataloaders

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Trainer:
    """Trainer for VisionToASCII model with VRAM optimization."""
    
    def __init__(self, config: dict):
        """
        Initialize trainer.
        
        Args:
            config: Training configuration dictionary
        """
        self.config = config
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Initialize tokenizer
        logger.info("Loading tokenizer...")
        self.tokenizer = GPT2Tokenizer.from_pretrained(config['model']['text_decoder'])
        self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Create model
        logger.info("Creating model...")
        self.model = create_model(
            vision_model=config['model']['vision_encoder'],
            text_model=config['model']['text_decoder'],
            freeze_vision=config['model']['freeze_vision']
        )
        
        # Enable gradient checkpointing for memory efficiency
        if config['training'].get('gradient_checkpointing', True):
            logger.info("Enabling gradient checkpointing")
            self.model.text_decoder.gradient_checkpointing_enable()
        
        self.model = self.model.to(self.device)
        
        # Create dataloaders
        logger.info("Loading datasets...")
        self.train_loader, self.val_loader = create_dataloaders(
            train_path=config['data']['train_path'],
            val_path=config['data']['val_path'],
            batch_size=config['training']['batch_size'],
            image_size=config['model'].get('image_size', 224),
            tokenizer=self.tokenizer,
            num_workers=config['training'].get('num_workers', 4)
        )
        
        # Setup optimizer
        self.optimizer = torch.optim.AdamW(
            [p for p in self.model.parameters() if p.requires_grad],
            lr=config['training']['learning_rate'],
            weight_decay=config['training'].get('weight_decay', 0.01)
        )
        
        # Setup learning rate scheduler
        total_steps = len(self.train_loader) * config['training']['max_epochs']
        warmup_steps = int(total_steps * config['training'].get('warmup_ratio', 0.1))
        
        self.scheduler = get_linear_schedule_with_warmup(
            self.optimizer,
            num_warmup_steps=warmup_steps,
            num_training_steps=total_steps
        )
        
        # Setup mixed precision training
        self.use_amp = config['training'].get('mixed_precision', 'fp16') in ['fp16', 'bf16']
        self.scaler = GradScaler() if self.use_amp else None
        
        # Gradient accumulation
        self.gradient_accumulation_steps = config['training'].get('gradient_accumulation', 1)
        
        # Tracking
        self.current_epoch = 0
        self.global_step = 0
        self.best_val_loss = float('inf')
        
        # Checkpointing
        self.checkpoint_dir = Path(config['training']['checkpoint_dir'])
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        # Wandb logging
        self.use_wandb = config['training'].get('use_wandb', False)
        if self.use_wandb:
            wandb.init(
                project=config['training'].get('wandb_project', 'pokeglyph'),
                config=config
            )
    
    def train_epoch(self) -> float:
        """
        Train for one epoch.
        
        Returns:
            Average training loss
        """
        self.model.train()
        total_loss = 0
        
        progress_bar = tqdm(self.train_loader, desc=f"Epoch {self.current_epoch + 1}")
        
        for step, batch in enumerate(progress_bar):
            # Move batch to device
            pixel_values = batch['image'].to(self.device)
            input_ids = batch['input_ids'].to(self.device)
            attention_mask = batch['attention_mask'].to(self.device)
            
            # Labels are the same as input_ids for language modeling
            labels = input_ids.clone()
            
            # Mixed precision forward pass
            with autocast(enabled=self.use_amp):
                outputs = self.model(
                    pixel_values=pixel_values,
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    labels=labels
                )
                
                loss = outputs['loss'] / self.gradient_accumulation_steps
            
            # Backward pass
            if self.use_amp:
                self.scaler.scale(loss).backward()
            else:
                loss.backward()
            
            # Update weights
            if (step + 1) % self.gradient_accumulation_steps == 0:
                if self.use_amp:
                    self.scaler.unscale_(self.optimizer)
                    torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                    self.scaler.step(self.optimizer)
                    self.scaler.update()
                else:
                    torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                    self.optimizer.step()
                
                self.scheduler.step()
                self.optimizer.zero_grad()
                self.global_step += 1
            
            # Track loss
            total_loss += loss.item() * self.gradient_accumulation_steps
            
            # Update progress bar
            progress_bar.set_postfix({
                'loss': loss.item() * self.gradient_accumulation_steps,
                'lr': self.scheduler.get_last_lr()[0]
            })
            
            # Log to wandb
            if self.use_wandb and self.global_step % 10 == 0:
                wandb.log({
                    'train/loss': loss.item() * self.gradient_accumulation_steps,
                    'train/lr': self.scheduler.get_last_lr()[0],
                    'train/step': self.global_step
                })
            
            # Clear cache periodically to prevent OOM
            if step % 50 == 0:
                torch.cuda.empty_cache()
        
        return total_loss / len(self.train_loader)
    
    @torch.no_grad()
    def validate(self) -> float:
        """
        Run validation.
        
        Returns:
            Average validation loss
        """
        self.model.eval()
        total_loss = 0
        
        progress_bar = tqdm(self.val_loader, desc="Validation")
        
        for batch in progress_bar:
            # Move batch to device
            pixel_values = batch['image'].to(self.device)
            input_ids = batch['input_ids'].to(self.device)
            attention_mask = batch['attention_mask'].to(self.device)
            labels = input_ids.clone()
            
            # Forward pass
            with autocast(enabled=self.use_amp):
                outputs = self.model(
                    pixel_values=pixel_values,
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    labels=labels
                )
                
                loss = outputs['loss']
            
            total_loss += loss.item()
            progress_bar.set_postfix({'val_loss': loss.item()})
        
        avg_val_loss = total_loss / len(self.val_loader)
        
        # Log to wandb
        if self.use_wandb:
            wandb.log({
                'val/loss': avg_val_loss,
                'val/epoch': self.current_epoch
            })
        
        return avg_val_loss
    
    def save_checkpoint(self, is_best: bool = False):
        """Save model checkpoint."""
        checkpoint_path = self.checkpoint_dir / f"checkpoint_epoch_{self.current_epoch}.pt"
        
        torch.save({
            'epoch': self.current_epoch,
            'global_step': self.global_step,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'scheduler_state_dict': self.scheduler.state_dict(),
            'best_val_loss': self.best_val_loss,
            'config': self.config
        }, checkpoint_path)
        
        logger.info(f"Checkpoint saved to {checkpoint_path}")
        
        if is_best:
            best_path = self.checkpoint_dir / "best_model.pt"
            torch.save({
                'epoch': self.current_epoch,
                'model_state_dict': self.model.state_dict(),
                'config': self.config
            }, best_path)
            logger.info(f"Best model saved to {best_path}")
    
    def train(self):
        """Main training loop."""
        logger.info("Starting training...")
        logger.info(f"Device: {self.device}")
        logger.info(f"Model parameters: {sum(p.numel() for p in self.model.parameters()):,}")
        logger.info(f"Trainable parameters: {sum(p.numel() for p in self.model.parameters() if p.requires_grad):,}")
        
        max_epochs = self.config['training']['max_epochs']
        
        for epoch in range(max_epochs):
            self.current_epoch = epoch
            
            # Train
            train_loss = self.train_epoch()
            logger.info(f"Epoch {epoch + 1}/{max_epochs} - Train Loss: {train_loss:.4f}")
            
            # Validate
            val_loss = self.validate()
            logger.info(f"Epoch {epoch + 1}/{max_epochs} - Val Loss: {val_loss:.4f}")
            
            # Save checkpoint
            is_best = val_loss < self.best_val_loss
            if is_best:
                self.best_val_loss = val_loss
            
            self.save_checkpoint(is_best=is_best)
            
            # Clear cache
            torch.cuda.empty_cache()
        
        logger.info("Training complete!")
        
        if self.use_wandb:
            wandb.finish()


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Train VisionToASCII model")
    parser.add_argument('--config', type=str, required=True,
                       help='Path to config YAML file')
    parser.add_argument('--resume', type=str, default=None,
                       help='Path to checkpoint to resume from')
    
    args = parser.parse_args()
    
    # Load config
    with open(args.config, 'r') as f:
        config = yaml.safe_load(f)
    
    # Create trainer
    trainer = Trainer(config)
    
    # Resume from checkpoint if provided
    if args.resume:
        checkpoint = torch.load(args.resume)
        trainer.model.load_state_dict(checkpoint['model_state_dict'])
        trainer.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        trainer.scheduler.load_state_dict(checkpoint['scheduler_state_dict'])
        trainer.current_epoch = checkpoint['epoch']
        trainer.global_step = checkpoint['global_step']
        trainer.best_val_loss = checkpoint['best_val_loss']
        logger.info(f"Resumed from checkpoint: {args.resume}")
    
    # Train
    trainer.train()


if __name__ == "__main__":
    main()
