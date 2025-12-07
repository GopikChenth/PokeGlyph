# PokéGlyph Setup Script for Windows
# Run with: .\setup.ps1

param(
    [switch]$SkipDataset,
    [switch]$SkipTraining,
    [switch]$TestOnly
)

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  PokéGlyph Setup Script" -ForegroundColor Cyan
Write-Host "  Vision-to-ASCII Pokémon Generator" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Function to check if command exists
function Test-Command {
    param($Command)
    $null -ne (Get-Command $Command -ErrorAction SilentlyContinue)
}

# Function to print status
function Write-Status {
    param($Message, $Status)
    if ($Status -eq "success") {
        Write-Host "✓ " -NoNewline -ForegroundColor Green
    } elseif ($Status -eq "error") {
        Write-Host "✗ " -NoNewline -ForegroundColor Red
    } elseif ($Status -eq "info") {
        Write-Host "→ " -NoNewline -ForegroundColor Yellow
    }
    Write-Host $Message
}

# Check Python installation
Write-Host "Checking prerequisites..." -ForegroundColor Yellow
Write-Host ""

if (-not (Test-Command python)) {
    Write-Status "Python not found!" "error"
    Write-Host "  Install Python 3.8+ from https://www.python.org/" -ForegroundColor Red
    exit 1
}

$pythonVersion = python --version
Write-Status "Python found: $pythonVersion" "success"

# Check CUDA
if (Test-Command nvidia-smi) {
    Write-Status "NVIDIA GPU detected" "success"
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | ForEach-Object {
        Write-Host "  $_" -ForegroundColor Gray
    }
} else {
    Write-Status "No NVIDIA GPU detected (CPU mode)" "info"
}

Write-Host ""

# Test only mode
if ($TestOnly) {
    Write-Host "Running installation test..." -ForegroundColor Yellow
    python test_setup.py
    exit $LASTEXITCODE
}

# Create virtual environment
Write-Host "Setting up virtual environment..." -ForegroundColor Yellow

if (-not (Test-Path "venv")) {
    Write-Status "Creating virtual environment..." "info"
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Status "Failed to create virtual environment" "error"
        exit 1
    }
    Write-Status "Virtual environment created" "success"
} else {
    Write-Status "Virtual environment already exists" "success"
}

# Activate virtual environment
Write-Status "Activating virtual environment..." "info"
& ".\venv\Scripts\Activate.ps1"

Write-Host ""

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
Write-Status "This may take 5-10 minutes..." "info"

pip install --upgrade pip | Out-Null
pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Status "Failed to install dependencies" "error"
    exit 1
}

Write-Status "Dependencies installed successfully" "success"
Write-Host ""

# Test installation
Write-Host "Testing installation..." -ForegroundColor Yellow
python test_setup.py
Write-Host ""

if ($SkipDataset) {
    Write-Status "Skipping dataset generation (--SkipDataset flag)" "info"
} else {
    # Dataset generation
    Write-Host "Do you want to generate the dataset? (Y/N)" -ForegroundColor Yellow
    Write-Host "  This will:" -ForegroundColor Gray
    Write-Host "  1. Download ~1025 Pokémon images (~2GB)" -ForegroundColor Gray
    Write-Host "  2. Generate ASCII art (requires pokemon-colorscripts)" -ForegroundColor Gray
    Write-Host "  3. Create training dataset" -ForegroundColor Gray
    Write-Host "  Time: ~2-3 hours" -ForegroundColor Gray
    Write-Host ""
    
    $response = Read-Host "Generate dataset? (Y/N)"
    
    if ($response -eq "Y" -or $response -eq "y") {
        Write-Host ""
        Write-Host "Starting dataset generation..." -ForegroundColor Yellow
        Write-Host ""
        
        # Create data directories
        New-Item -ItemType Directory -Force -Path "data\images" | Out-Null
        New-Item -ItemType Directory -Force -Path "data\ascii" | Out-Null
        
        # Download images
        Write-Status "Step 1/3: Downloading Pokémon images..." "info"
        python scripts/download_pokemon_images.py --output data/images --max 1025
        
        if ($LASTEXITCODE -ne 0) {
            Write-Status "Failed to download images" "error"
            exit 1
        }
        
        Write-Status "Images downloaded" "success"
        Write-Host ""
        
        # Generate ASCII
        Write-Status "Step 2/3: Generating ASCII art..." "info"
        Write-Host "  NOTE: This requires pokemon-colorscripts to be installed" -ForegroundColor Yellow
        Write-Host "  Install from: https://gitlab.com/phoneybadger/pokemon-colorscripts" -ForegroundColor Yellow
        Write-Host ""
        
        if (-not (Test-Command pokemon-colorscripts)) {
            Write-Status "pokemon-colorscripts not found!" "error"
            Write-Host "  Install it first, then run: python scripts/generate_ascii_dataset.py" -ForegroundColor Red
        } else {
            python scripts/generate_ascii_dataset.py --metadata data/pokemon_metadata.json --output data/ascii
            
            if ($LASTEXITCODE -ne 0) {
                Write-Status "Failed to generate ASCII art" "error"
                exit 1
            }
            
            Write-Status "ASCII art generated" "success"
        }
        
        Write-Host ""
        
        # Create dataset
        Write-Status "Step 3/3: Creating training dataset..." "info"
        python scripts/create_dataset.py --input data/ascii_dataset.json --output data/dataset.jsonl
        
        if ($LASTEXITCODE -ne 0) {
            Write-Status "Failed to create dataset" "error"
            exit 1
        }
        
        Write-Status "Training dataset created" "success"
        Write-Host ""
        
        Write-Host "Dataset generation complete!" -ForegroundColor Green
        Write-Host ""
    }
}

if ($SkipTraining) {
    Write-Status "Skipping training (--SkipTraining flag)" "info"
} else {
    # Training
    Write-Host "Do you want to start training now? (Y/N)" -ForegroundColor Yellow
    Write-Host "  This will:" -ForegroundColor Gray
    Write-Host "  1. Train the model for 50 epochs" -ForegroundColor Gray
    Write-Host "  2. Use ~3.2GB VRAM (4GB GPU config)" -ForegroundColor Gray
    Write-Host "  3. Take ~4-6 hours on RTX 3050" -ForegroundColor Gray
    Write-Host ""
    
    $response = Read-Host "Start training? (Y/N)"
    
    if ($response -eq "Y" -or $response -eq "y") {
        Write-Host ""
        Write-Host "Starting training..." -ForegroundColor Yellow
        Write-Host ""
        
        # Create checkpoint directory
        New-Item -ItemType Directory -Force -Path "models\checkpoints" | Out-Null
        
        # Start training
        python src/train.py --config configs/train_config.yaml
        
        if ($LASTEXITCODE -ne 0) {
            Write-Status "Training failed or interrupted" "error"
        } else {
            Write-Status "Training complete!" "success"
        }
    }
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host ""

if ($SkipDataset) {
    Write-Host "1. Generate dataset:" -ForegroundColor Gray
    Write-Host "   python scripts/download_pokemon_images.py" -ForegroundColor White
    Write-Host "   python scripts/generate_ascii_dataset.py" -ForegroundColor White
    Write-Host "   python scripts/create_dataset.py" -ForegroundColor White
    Write-Host ""
}

if ($SkipTraining -or $SkipDataset) {
    Write-Host "2. Train the model:" -ForegroundColor Gray
    Write-Host "   python src/train.py --config configs/train_config.yaml" -ForegroundColor White
    Write-Host ""
}

Write-Host "3. Generate ASCII art:" -ForegroundColor Gray
Write-Host "   pokegen pikachu" -ForegroundColor White
Write-Host "   pokegen charizard --shiny" -ForegroundColor White
Write-Host "   pokegen --img custom.png -o output.txt" -ForegroundColor White
Write-Host ""

Write-Host "4. See examples:" -ForegroundColor Gray
Write-Host "   python examples/usage_examples.py" -ForegroundColor White
Write-Host ""

Write-Host "For more information, see:" -ForegroundColor Gray
Write-Host "  - README.md" -ForegroundColor White
Write-Host "  - QUICKSTART.md" -ForegroundColor White
Write-Host "  - PROJECT_OVERVIEW.md" -ForegroundColor White
Write-Host ""

Write-Host "Enjoy PokéGlyph! 🎮✨" -ForegroundColor Cyan
