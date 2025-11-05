#!/bin/bash

# Setup script for Calendar Display on Raspberry Pi Zero 2 W

echo "Setting up Calendar Display application..."
echo "========================================"

# Update system packages
echo "Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install required system packages
echo "Installing system dependencies..."
sudo apt install -y python3-pip python3-venv python3-dev git

# Install SPI tools and enable SPI
echo "Enabling SPI interface..."
sudo raspi-config nonint do_spi 0

# Install fonts
echo "Installing fonts..."
sudo apt install -y fonts-dejavu-core

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
else
    echo "Virtual environment already exists, skipping creation..."
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip

# Try to install requirements, with fallback for Pillow
echo "Installing requirements..."
if ! pip install -r requirements.txt; then
    echo "Standard installation failed, trying alternative approach..."
    
    # Install system dependencies for Pillow
    echo "Installing system dependencies for Pillow..."
    sudo apt install -y libjpeg-dev zlib1g-dev libfreetype6-dev liblcms2-dev libopenjp2-7-dev libtiff5-dev libwebp-dev
    
    # Try installing Pillow from system package first
    echo "Trying system Pillow package..."
    sudo apt install -y python3-pil
    
    # Install other requirements individually
    echo "Installing other requirements individually..."
    pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
    pip install pytz python-dateutil spidev RPi.GPIO
    
    # Try Pillow again with newer version
    pip install --upgrade Pillow || echo "Warning: Pillow installation failed, but system package may work"
    
    # Setup Waveshare library following official documentation
    echo "Setting up Waveshare e-Paper library..."
    ./setup_waveshare.sh || echo "Warning: Waveshare library setup failed"
fi

# Make the main script executable
chmod +x calendar_display.py

# Create systemd service file for automatic startup (optional)
echo "Creating systemd service file..."
sudo tee /etc/systemd/system/calendar-display.service > /dev/null <<EOF
[Unit]
Description=Calendar Display Service
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=\$USER
WorkingDirectory=$PWD
Environment=PATH=$PWD/venv/bin
ExecStart=$PWD/venv/bin/python $PWD/scheduled_runner.py
Restart=always
RestartSec=30
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

echo ""
echo "Setup completed!"
echo ""
echo "Next steps:"
echo "1. Make sure your Google credentials.json file is in this directory"
echo "2. Set up Waveshare library: ./setup_waveshare.sh"
echo "3. Run: source venv/bin/activate"
echo "4. Run: python calendar_display.py"
echo ""
echo "To enable automatic startup:"
echo "sudo systemctl enable calendar-display.service"
echo "sudo systemctl start calendar-display.service"
echo ""
echo "To run manually with updates every 30 minutes:"
echo "python scheduled_runner.py"