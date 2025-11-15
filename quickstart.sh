#!/bin/bash

# PhonePe Pulse Project - Quick Start Script
# This script automates the setup and launch process

set -e  # Exit on error

echo "======================================================================"
echo "  PhonePe Pulse Transaction Insights - Quick Start"
echo "======================================================================"
echo ""

# Check Python installation
echo "1. Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "   ✓ Python $PYTHON_VERSION found"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo "2. Creating virtual environment..."
    python3 -m venv venv
    echo "   ✓ Virtual environment created"
else
    echo ""
    echo "2. Virtual environment already exists"
    echo "   ✓ Skipping creation"
fi

# Activate virtual environment
echo ""
echo "3. Activating virtual environment..."
source venv/bin/activate
echo "   ✓ Virtual environment activated"

# Install dependencies
echo ""
echo "4. Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "   ✓ Dependencies installed"

# Check if data exists
echo ""
echo "5. Checking PhonePe Pulse data..."
if [ ! -d "phonepe_data/data" ]; then
    echo "   Data not found. Cloning repository..."
    git clone https://github.com/PhonePe/pulse.git phonepe_data
    echo "   ✓ Data cloned successfully"
else
    echo "   ✓ Data directory found"
fi

# Check if database exists
echo ""
echo "6. Checking database..."
if [ ! -f "phonepe_pulse.db" ]; then
    echo "   Database not found. Running data extraction..."
    echo "   This may take 5-10 minutes..."
    python src/database_loader.py
    echo "   ✓ Database created and data loaded"
else
    echo "   ✓ Database file found"
    read -p "   Do you want to reload the database? (y/N): " reload
    if [ "$reload" = "y" ] || [ "$reload" = "Y" ]; then
        rm phonepe_pulse.db
        python src/database_loader.py
        echo "   ✓ Database recreated"
    fi
fi

echo ""
echo "======================================================================"
echo "  Setup Complete!"
echo "======================================================================"
echo ""
echo "Starting Streamlit dashboard..."
echo "The dashboard will open in your browser at http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Launch Streamlit
streamlit run app.py
