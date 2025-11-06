"""
Google Calendar plugin for the e-paper display system.
"""

import os
import sys
from datetime import datetime
from typing import Dict, Any, List
from PIL import Image, ImageDraw
import pytz
import logging

# Add parent directory to path to import calendar_api
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plugins.base_plugin import BasePlugin

try:
    from calendar_api import CalendarAPI
except ImportError:
    logging.error("Could not import calendar_api. Make sure it's available.")
    CalendarAPI = None


class CalendarPlugin(BasePlugin):
    """Plugin to display Google Calendar events."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.timezone = config.get('timezone', 'America/New_York')
        self.calendar_api = CalendarAPI() if CalendarAPI else None
        
    @property
    def display_name(self) -> str:
        return "Calendar"
    
    @property
    def refresh_interval(self) -> int:
        return 300  # 5 minutes
    
    def generate_display(self, width: int, height: int) -> Image.Image:
        """Generate calendar display using the existing design."""
        # Create image with white background
        image = Image.new('1', (width, height), 1)  # 1-bit image, 1=white, 0=black
        draw = ImageDraw.Draw(image)
        
        current_time = datetime.now(pytz.timezone(self.timezone))
        
        # Get fonts
        try:
            font_title = self.get_font(22, bold=True)
            font_large = self.get_font(16, bold=True)
            font_medium = self.get_font(14)
            font_small = self.get_font(11)
            font_tiny = self.get_font(9)
        except:
            font_title = self.get_font(16, bold=True)
            font_large = self.get_font(14, bold=True)
            font_medium = self.get_font(12)
            font_small = self.get_font(10)
            font_tiny = self.get_font(8)
        
        # === HEADER DESIGN ===
        header_height = 50
        
        # Draw elegant header background
        draw.rectangle([(0, 0), (width, header_height)], fill=0)
        
        # Main title
        title_text = "📅 Today's Schedule"
        draw.text((15, 8), title_text, font=font_title, fill=1)
        
        # Date subtitle
        date_text = current_time.strftime('%A, %B %d, %Y')
        draw.text((15, 30), date_text, font=font_small, fill=1)
        
        # === CONTENT AREA ===
        content_start_y = header_height + 10
        
        # Get meetings
        meetings = self._get_formatted_meetings()
        
        if not meetings or len(meetings) == 0:
            # Elegant "no meetings" message
            no_meeting_y = content_start_y + 40
            draw.text((width//2 - 70, no_meeting_y), "✨ No meetings today", font=font_medium, fill=0)
            draw.text((width//2 - 45, no_meeting_y + 20), "Enjoy your free time!", font=font_small, fill=0)
        else:
            # Draw meetings with beautiful cards
            y_pos = content_start_y
            card_height = 48
            card_margin = 8
            
            for i, meeting in enumerate(meetings[:5]):  # Show 5 meetings
                if y_pos + card_height > height - 35:
                    break
                
                # Card background with subtle border
                card_x = 10
                card_width = width - 20
                
                # Draw card shadow (offset)
                draw.rectangle([
                    (card_x + 2, y_pos + 2),
                    (card_x + card_width + 2, y_pos + card_height + 2)
                ], outline=0, fill=None, width=1)
                
                # Draw main card
                draw.rectangle([
                    (card_x, y_pos),
                    (card_x + card_width, y_pos + card_height)
                ], outline=0, fill=1, width=2)
                
                # Time indicator (left side)
                time_width = 70
                draw.rectangle([
                    (card_x + 2, y_pos + 2),
                    (card_x + time_width, y_pos + card_height - 2)
                ], fill=0)
                
                # Meeting time (white text on black background)
                time_parts = meeting['time'].split(' - ')
                if len(time_parts) >= 1:
                    start_time = time_parts[0].replace(':00', '')
                    draw.text((card_x + 8, y_pos + 8), start_time, font=font_small, fill=1)
                    if len(time_parts) > 1:
                        end_time = time_parts[1].replace(':00', '')
                        draw.text((card_x + 8, y_pos + 22), end_time, font=font_tiny, fill=1)
                
                # Meeting title (main content area)
                title_x = card_x + time_width + 10
                title_max_width = 35  # Character limit for title
                title = meeting['title'][:title_max_width] + "..." if len(meeting['title']) > title_max_width else meeting['title']
                draw.text((title_x, y_pos + 6), title, font=font_medium, fill=0)
                
                # Meeting date (if different from today)
                date_line = meeting['date'] if meeting['date'] != current_time.strftime('%a, %b %d') else "Today"
                draw.text((title_x, y_pos + 22), date_line, font=font_small, fill=0)
                
                # Location (if available)
                if meeting['location']:
                    location = meeting['location'][:25] + "..." if len(meeting['location']) > 25 else meeting['location']
                    draw.text((title_x, y_pos + 34), f"📍 {location}", font=font_tiny, fill=0)
                
                y_pos += card_height + card_margin
        
        # === FOOTER ===
        footer_y = height - 25
        
        # Draw footer separator line
        draw.line([(15, footer_y - 5), (width - 15, footer_y - 5)], fill=0, width=1)
        
        # Status and update time
        update_text = f"Updated at {current_time.strftime('%I:%M %p')}"
        draw.text((15, footer_y), update_text, font=font_tiny, fill=0)
        
        # Connection status indicator
        status_text = "🟢 Connected"
        try:
            text_width = draw.textlength(status_text, font=font_tiny)
        except AttributeError:
            # Fallback for older PIL versions
            text_width = len(status_text) * 6  # Approximate width
        draw.text((width - text_width - 15, footer_y), status_text, font=font_tiny, fill=0)
        
        return image
    
    def _get_formatted_meetings(self) -> List[Dict[str, str]]:
        """Get and format meetings from Google Calendar."""
        if not self.calendar_api:
            return []
            
        try:
            # Authenticate if needed
            if not self.calendar_api.service:
                if not self.calendar_api.authenticate():
                    return []
            
            # Get meetings
            meetings = self.calendar_api.get_next_meetings(5)
            if not meetings:
                return []
            
            # Format meetings for display
            formatted_meetings = []
            for meeting in meetings:
                formatted = self.calendar_api.format_meeting_for_display(meeting, self.timezone)
                if formatted:
                    formatted_meetings.append(formatted)
            
            return formatted_meetings
            
        except Exception as e:
            logging.error(f"Error getting calendar meetings: {e}")
            return []
    
    def validate_config(self) -> bool:
        """Validate calendar configuration."""
        if not CalendarAPI:
            logging.warning("Calendar plugin: CalendarAPI not available")
            return False
            
        # Check if credentials files exist
        required_files = ['credentials.json']
        for file in required_files:
            if not os.path.exists(file):
                logging.warning(f"Calendar plugin: {file} not found")
                return False
        return True