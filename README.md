# Calendar Display for Waveshare 4.2" E-Paper

A Python application that displays your next five Google Calendar meetings on a Waveshare 4.2 inch e-paper display, optimized for Raspberry Pi Zero 2 W.

## Features

- 📅 Displays next 5 upcoming meetings from Google Calendar
- 🖥️ Optimized for Waveshare 4.2" e-paper display (400x300 pixels)
- ⚡ Low power consumption with display sleep mode
- 🔄 Automatic periodic updates (configurable interval)
- 🕐 Timezone-aware time display
- 📍 Shows meeting locations when available
- 🛡️ Error handling and graceful shutdown
- 🚀 Easy setup with automated installation script

## Hardware Requirements

- Raspberry Pi Zero 2 W (or any Raspberry Pi with GPIO)
- Waveshare 4.2 inch e-Paper Module (400x300 resolution)
- MicroSD card (8GB or larger)
- Internet connection for Google Calendar API access

## Hardware Connections

Connect the Waveshare 4.2" e-paper display to your Raspberry Pi using SPI:

| e-Paper | Raspberry Pi |
|---------|--------------|
| VCC     | 3.3V         |
| GND     | GND          |
| DIN     | GPIO10 (SPI0_MOSI) |
| CLK     | GPIO11 (SPI0_SCLK) |
| CS      | GPIO8 (SPI0_CE0_N) |
| DC      | GPIO25       |
| RST     | GPIO17       |
| BUSY    | GPIO24       |

## Software Setup

### Prerequisites

1. **Enable SPI Interface**:
   ```bash
   sudo raspi-config
   # Navigate to Interfacing Options > SPI > Enable
   ```

2. **Google Calendar API Setup**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing one
   - Enable the Google Calendar API
   - Create credentials (OAuth 2.0 Client IDs for Desktop Application)
   - Download the credentials file as `credentials.json`
   - Place `credentials.json` in the project directory

### Installation

1. **Clone or download this project** to your Raspberry Pi:
   ```bash
   cd /home/pi
   git clone <your-repo-url> calpanel
   cd calpanel
   ```

2. **Place your Google credentials**:
   - Copy your `credentials.json` file to the project directory

3. **Run the setup scripts**:
   ```bash
   chmod +x setup.sh setup_waveshare.sh
   ./setup.sh
   ./setup_waveshare.sh
   ```

   This will:
   - Update system packages
   - Install required dependencies
   - Enable SPI interface
   - Create or reuse Python virtual environment
   - Install Python packages
   - Download and set up official Waveshare e-Paper library
   - Set up systemd service for auto-start

#### Alternative Installation (if setup.sh fails)

If the automated setup fails due to package compilation issues:

```bash
# Install system packages
sudo apt install python3-pil python3-spidev python3-rpi.gpio

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install requirements manually
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
pip install pytz python-dateutil spidev RPi.GPIO Pillow

# Set up Waveshare library (following official documentation)
./setup_waveshare.sh
```

## Usage

### Manual Run (One-time)

```bash
# Activate virtual environment
source venv/bin/activate

# Run the application once
python calendar_display.py
```

### Scheduled Updates

For automatic updates every 30 minutes:

```bash
# Activate virtual environment
source venv/bin/activate

# Run with automatic updates
python scheduled_runner.py
```

### Automatic Startup (Service)

To run automatically on boot:

```bash
# Enable the service
sudo systemctl enable calendar-display.service

# Start the service
sudo systemctl start calendar-display.service

# Check status
sudo systemctl status calendar-display.service

# View logs
sudo journalctl -u calendar-display.service -f
```

## Configuration

Edit `config.py` to customize:

- **Display settings**: Screen dimensions, fonts
- **GPIO pins**: Hardware connections
- **Update interval**: How often to refresh (default: 30 minutes)
- **Timezone**: Your local timezone (default: America/New_York)
- **Max meetings**: Number of meetings to display (default: 5)

## File Structure

```
calpanel/
├── calendar_display.py        # Main application with card-based UI
├── calendar_api.py            # Google Calendar integration
├── config.py                 # Configuration settings
├── scheduled_runner.py       # Automatic update scheduler
├── generate_calendar_token.py # Token generator for host machines
├── setup.sh                 # Main installation script
├── setup_waveshare.sh       # Waveshare library setup
├── requirements.txt         # Python dependencies
├── credentials.json         # Google API credentials (you provide)
├── calendar_token.json      # Generated OAuth token (auto-created)
├── gmail_token.json         # Legacy token file (auto-created)
└── README.md               # This documentation
```

**Note**: This application uses **only** the official Waveshare e-Paper library from their GitHub repository. All custom drivers have been removed for maximum reliability and compatibility.

## Troubleshooting

### Common Issues

1. **SPI not enabled**:
   ```bash
   sudo raspi-config
   # Enable SPI in Interfacing Options
   sudo reboot
   ```

2. **Permission denied for GPIO**:
   ```bash
   sudo usermod -a -G gpio pi
   sudo reboot
   ```

3. **Google Authentication fails**:
   - Ensure `credentials.json` is correct
   - Delete `calendar_token.json` and re-authenticate
   - Check internet connection

4. **Display not responding**:
   - Check wiring connections
   - Verify SPI is enabled
   - Test with a simple SPI program

5. **Pillow installation fails** (common on newer Python versions):
   ```bash
   # Install system dependencies
   sudo apt install libjpeg-dev zlib1g-dev libfreetype6-dev
   
   # Use system package instead
   sudo apt install python3-pil
   
   # Or try newer Pillow version
   pip install --upgrade Pillow
   ```

6. **Font not found errors**:
   ```bash
   sudo apt install fonts-dejavu-core
   ```

### Debug Mode

For detailed logging, modify the scripts to include:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Manual Testing

Test individual components:

```bash
# Test Google Calendar API
python -c "from calendar_api import CalendarAPI; api = CalendarAPI(); print(api.get_next_meetings())"

# Test display (clears screen)
python -c "from waveshare_epd import epd4in2_V2; epd = epd4in2_V2.EPD(); epd.init(); epd.Clear(); epd.sleep()"
```

## Power Optimization

The application is optimized for low power consumption:

- Display enters sleep mode between updates
- Minimal CPU usage during idle periods
- Configurable update intervals
- Graceful shutdown on system signals

For battery operation, consider:
- Using a larger battery pack
- Increasing update intervals
- Adding a real-time clock (RTC) module

## Customization

### Display Layout

The application features a modern card-based interface. Modify [`create_calendar_image()`](calendar_display.py:1) in [`calendar_display.py`](calendar_display.py:1) to customize:
- Meeting card layout and spacing
- Font sizes and typography
- Header and footer styling
- Card shadows and visual effects

### Meeting Filtering

Customize [`get_next_meetings()`](calendar_api.py:1) in [`calendar_api.py`](calendar_api.py:1) to:
- Filter events by calendar name
- Skip all-day events or specific types
- Add location or attendee information
- Modify time ranges and limits

## License

This project is open source. Feel free to modify and distribute.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Verify hardware connections
3. Check system logs
4. Test components individually

## Credits

- Waveshare for the e-paper display and initial driver code
- Google for the Calendar API
- Raspberry Pi Foundation for the excellent hardware platform