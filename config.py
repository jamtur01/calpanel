#!/usr/bin/python
# -*- coding:utf-8 -*-
"""
Configuration settings for the Calendar Display application
"""

# Display settings
DISPLAY_WIDTH = 400
DISPLAY_HEIGHT = 300

# GPIO Pin configuration for Waveshare 4.2" e-Paper
RST_PIN = 17
DC_PIN = 25
CS_PIN = 8
BUSY_PIN = 24

# Calendar settings
MAX_MEETINGS = 5
DEFAULT_TIMEZONE = 'America/New_York'

# Update interval (in seconds)
UPDATE_INTERVAL = 1800  # 30 minutes

# Google API settings
CREDENTIALS_FILE = 'credentials.json'
CALENDAR_TOKEN_FILE = 'calendar_token.json'

# Font paths (fallback to default if not found)
FONT_PATHS = {
    'large': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    'medium': '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    'small': '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
}

FONT_SIZES = {
    'large': 18,
    'medium': 14,
    'small': 12
}

# Display layout settings
HEADER_HEIGHT = 30
MEETING_HEIGHT = 50
MARGIN = 10