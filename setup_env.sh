#!/bin/bash
#
# Setup Virtual Environment for Disk Analyzer
# 
# Copyright (c) 2025 Kedar Joshi
# Licensed under the MIT License

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${SCRIPT_DIR}/venv"

echo "====================================="
echo "Disk Analyzer - Environment Setup"
echo "====================================="
echo ""

# Check if Python3 is available
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not installed or not in PATH"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Found Python $PYTHON_VERSION"

# Check if virtual environment already exists
if [ -d "$VENV_DIR" ]; then
    echo ""
    echo "Virtual environment already exists at: $VENV_DIR"
    read -p "Do you want to recreate it? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Removing existing virtual environment..."
        rm -rf "$VENV_DIR"
    else
        echo "Using existing virtual environment."
        echo ""
        echo "To activate the virtual environment manually:"
        echo "  For bash/zsh: source $VENV_DIR/bin/activate"
        echo "  For tcsh:     source $VENV_DIR/bin/activate.csh"
        echo "  For fish:     source $VENV_DIR/bin/activate.fish"
        exit 0
    fi
fi

# Create virtual environment
echo ""
echo "Creating virtual environment at: $VENV_DIR"
python3 -m venv "$VENV_DIR"

if [ ! -f "$VENV_DIR/bin/activate" ]; then
    echo "Error: Failed to create virtual environment"
    exit 1
fi

echo "✓ Virtual environment created successfully"

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source "$VENV_DIR/bin/activate"

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip -q

# Install requirements
echo ""
echo "Installing dependencies from requirements.txt..."
if [ -f "$SCRIPT_DIR/requirements.txt" ]; then
    pip install -r "$SCRIPT_DIR/requirements.txt"
    echo "✓ Dependencies installed successfully"
else
    echo "Warning: requirements.txt not found, skipping dependency installation"
fi

# Deactivate
deactivate

echo ""
echo "====================================="
echo "Setup Complete!"
echo "====================================="
echo ""
echo "To activate the virtual environment:"
echo "  For bash/zsh: source $VENV_DIR/bin/activate"
echo "  For tcsh:     source $VENV_DIR/bin/activate.csh"
echo "  For fish:     source $VENV_DIR/bin/activate.fish"
echo ""
echo "To run the disk analyzer:"
echo "  ./run_analysis.sh --path /path/to/directory"
echo ""
