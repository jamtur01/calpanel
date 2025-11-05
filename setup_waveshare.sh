#!/bin/bash

# Setup Waveshare e-Paper library following official documentation
# https://www.waveshare.com/wiki/4.2inch_e-Paper_Module_Manual#Working_With_Raspberry_Pi

echo "Setting up Waveshare e-Paper library..."
echo "========================================"

# Create lib directory if it doesn't exist
if [ ! -d "lib" ]; then
    echo "Creating lib directory..."
    mkdir lib
fi

# Download Waveshare e-Paper library
if [ ! -d "e-Paper" ]; then
    echo "Downloading Waveshare e-Paper library..."
    git clone https://github.com/waveshare/e-Paper.git
else
    echo "Waveshare library already exists, updating..."
    cd e-Paper && git pull && cd ..
fi

# Copy the Python library files to our lib directory
echo "Copying library files..."
cp -r e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd lib/ 2>/dev/null || {
    # Try alternative path structure
    cp -r e-Paper/RaspberryPi/python/lib/waveshare_epd lib/ 2>/dev/null || {
        echo "Warning: Could not find waveshare_epd library in expected location"
        echo "Please check the e-Paper directory structure"
        ls -la e-Paper/
    }
}

# Copy example fonts if available
if [ -d "e-Paper/RaspberryPi_JetsonNano/python/pic" ]; then
    cp -r e-Paper/RaspberryPi_JetsonNano/python/pic . 2>/dev/null
elif [ -d "e-Paper/RaspberryPi/python/pic" ]; then
    cp -r e-Paper/RaspberryPi/python/pic . 2>/dev/null
fi

# Make sure lib directory is in our path
echo "# Add waveshare library to Python path" >> ~/.bashrc
echo "export PYTHONPATH=\$PYTHONPATH:$(pwd)/lib" >> ~/.bashrc

echo ""
echo "Waveshare library setup completed!"
echo ""
echo "Library files should now be available in the lib/ directory"
echo "You may need to run: source ~/.bashrc"
echo "Or restart your terminal session"