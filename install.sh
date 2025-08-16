#!/bin/bash
set -e

echo "Installing markdown slide splitter dependencies..."

# Check OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "Detected Linux - installing via apt"
    sudo apt update
    sudo apt install -y nodejs npm poppler-utils
elif [[ "$OSTYPE" == "darwin"* ]]; then
    echo "Detected macOS - installing via homebrew"
    if ! command -v brew &> /dev/null; then
        echo "Error: Homebrew not found. Please install from https://brew.sh"
        exit 1
    fi
    brew install node poppler
else
    echo "Unsupported OS: $OSTYPE"
    echo "Please install manually: nodejs, npm, poppler-utils"
    exit 1
fi

# Install Node.js dependencies globally
echo "Installing Node.js packages globally..."
npm install -g markdown-it puppeteer

# Install Python dependencies
echo "Installing Python packages..."
pip install -r requirements.txt

echo "Installation complete!"
echo ""
echo "Usage: python3 markdown_to_pdf_slides.py input.md output_dir/"