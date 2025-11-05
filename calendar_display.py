#!/usr/bin/python
# -*- coding:utf-8 -*-
"""
Main application for displaying Google Calendar meetings on Waveshare 4.2 inch e-paper display
Optimized for Raspberry Pi Zero 2 W
"""

import sys
import os
import time
import logging
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import pytz

# Add waveshare library path (following Waveshare documentation pattern)
picdir = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'pic')
libdir = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'lib')
if os.path.exists(libdir):
    sys.path.append(libdir)

# Import Waveshare library
try:
    from waveshare_epd import epd4in2_V2
except ImportError:
    try:
        import epd4in2_V2
    except ImportError:
        print("ERROR: Waveshare e-Paper library not found!")
        print("Please run: ./setup_waveshare.sh")
        sys.exit(1)

# Import our custom modules
from calendar_api import CalendarAPI

class CalendarDisplay:
    def __init__(self, timezone='America/New_York'):
        # Initialize Waveshare display
        self.epd = epd4in2_V2.EPD()
        self.calendar_api = CalendarAPI()
        self.timezone = timezone
        
        # Display settings
        self.width = self.epd.width
        self.height = self.epd.height
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        
        # Try to load fonts with better sizing for readability
        try:
            self.font_title = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
            self.font_large = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
            self.font_medium = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
            self.font_small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
            self.font_tiny = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 9)
        except:
            # Fallback to default font
            self.font_title = ImageFont.load_default()
            self.font_large = ImageFont.load_default()
            self.font_medium = ImageFont.load_default()
            self.font_small = ImageFont.load_default()
            self.font_tiny = ImageFont.load_default()
            
    def initialize_display(self):
        """Initialize the e-paper display"""
        try:
            logging.info("epd4in2 Demo")
            logging.info("init and Clear")
            
            self.epd.init()
            self.epd.Clear()
                
            logging.info("Display initialized successfully")
            return True
        except Exception as e:
            logging.error(f"Error initializing display: {e}")
            return False
            
    def create_calendar_image(self, meetings):
        """Create a beautifully designed calendar image with modern layout"""
        # Create a white background image
        image = Image.new('1', (self.width, self.height), 1)  # 1-bit image, 1=white, 0=black
        draw = ImageDraw.Draw(image)
        
        current_time = datetime.now(pytz.timezone(self.timezone))
        
        # === HEADER DESIGN ===
        header_height = 50  # Increased height to prevent cropping
        
        # Draw elegant header background
        draw.rectangle([(0, 0), (self.width, header_height)], fill=0)
        
        # Main title
        title_text = "📅 Today's Schedule"
        draw.text((15, 8), title_text, font=self.font_title, fill=1)
        
        # Date subtitle with more space
        date_text = current_time.strftime('%A, %B %d, %Y')
        draw.text((15, 30), date_text, font=self.font_small, fill=1)
        
        # === CONTENT AREA ===
        content_start_y = header_height + 10  # Adjusted spacing
        
        if not meetings or len(meetings) == 0:
            # Elegant "no meetings" message
            no_meeting_y = content_start_y + 40
            draw.text((self.width//2 - 70, no_meeting_y), "✨ No meetings today", font=self.font_medium, fill=0)
            draw.text((self.width//2 - 45, no_meeting_y + 20), "Enjoy your free time!", font=self.font_small, fill=0)
        else:
            # Draw meetings with beautiful cards
            y_pos = content_start_y
            card_height = 48
            card_margin = 8
            
            for i, meeting in enumerate(meetings[:4]):  # Limit to 4 meetings for better spacing
                if y_pos + card_height > self.height - 35:
                    break
                
                # Card background with subtle border
                card_x = 10
                card_width = self.width - 20
                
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
                    draw.text((card_x + 8, y_pos + 8), start_time, font=self.font_small, fill=1)
                    if len(time_parts) > 1:
                        end_time = time_parts[1].replace(':00', '')
                        draw.text((card_x + 8, y_pos + 22), end_time, font=self.font_tiny, fill=1)
                
                # Meeting title (main content area)
                title_x = card_x + time_width + 10
                title_max_width = 35  # Character limit for title
                title = meeting['title'][:title_max_width] + "..." if len(meeting['title']) > title_max_width else meeting['title']
                draw.text((title_x, y_pos + 6), title, font=self.font_medium, fill=0)
                
                # Meeting date (if different from today)
                date_line = meeting['date'] if meeting['date'] != current_time.strftime('%a, %b %d') else "Today"
                draw.text((title_x, y_pos + 22), date_line, font=self.font_small, fill=0)
                
                # Location (if available)
                if meeting['location']:
                    location = meeting['location'][:25] + "..." if len(meeting['location']) > 25 else meeting['location']
                    draw.text((title_x, y_pos + 34), f"📍 {location}", font=self.font_tiny, fill=0)
                
                y_pos += card_height + card_margin
        
        # === FOOTER ===
        footer_y = self.height - 25
        
        # Draw footer separator line
        draw.line([(15, footer_y - 5), (self.width - 15, footer_y - 5)], fill=0, width=1)
        
        # Status and update time
        update_text = f"Updated at {current_time.strftime('%I:%M %p')}"
        draw.text((15, footer_y), update_text, font=self.font_tiny, fill=0)
        
        # Connection status indicator
        status_text = "🟢 Connected"
        try:
            text_width = draw.textlength(status_text, font=self.font_tiny)
        except AttributeError:
            # Fallback for older PIL versions
            text_width = len(status_text) * 6  # Approximate width
        draw.text((self.width - text_width - 15, footer_y), status_text, font=self.font_tiny, fill=0)
        
        return image
    
    def display_meetings(self):
        """Fetch meetings and display them on the e-paper screen"""
        try:
            print("Fetching calendar meetings...")
            
            # Get meetings from Google Calendar
            meetings = self.calendar_api.get_next_meetings(5)
            
            if meetings is None:
                print("Failed to fetch meetings")
                return False
                
            print(f"Found {len(meetings)} upcoming meetings")
            
            # Format meetings for display
            formatted_meetings = []
            for meeting in meetings:
                formatted = self.calendar_api.format_meeting_for_display(meeting, self.timezone)
                if formatted:
                    formatted_meetings.append(formatted)
            
            # Create the display image
            print("Creating display image...")
            image = self.create_calendar_image(formatted_meetings)
            
            # Convert image to display buffer
            print("Converting to display buffer...")
            buffer = self.epd.getbuffer(image)
            
            # Display on e-paper
            print("Updating e-paper display...")
            self.epd.display(buffer)
            
            print("Display updated successfully!")
            return True
            
        except Exception as e:
            print(f"Error displaying meetings: {e}")
            return False
    
    def clear_display(self):
        """Clear the e-paper display"""
        try:
            print("Clearing display...")
            self.epd.Clear()
            print("Display cleared")
        except Exception as e:
            print(f"Error clearing display: {e}")
    
    def sleep_display(self):
        """Put the display to sleep to save power"""
        try:
            print("Putting display to sleep...")
            self.epd.sleep()
            print("Display sleeping")
        except Exception as e:
            print(f"Error putting display to sleep: {e}")
    
    def cleanup(self):
        """Clean up GPIO and display resources"""
        try:
            epd4in2_V2.epdconfig.module_exit(cleanup=True)
            print("Cleanup completed")
        except Exception as e:
            print(f"Error during cleanup: {e}")

def main():
    """Main application entry point"""
    print("Starting Calendar Display Application")
    print("=" * 40)
    
    calendar_display = CalendarDisplay()
    
    try:
        # Initialize display
        if not calendar_display.initialize_display():
            print("Failed to initialize display. Exiting.")
            return 1
        
        # Authenticate with Google Calendar API
        print("Authenticating with Google Calendar...")
        if not calendar_display.calendar_api.authenticate():
            print("Failed to authenticate with Google Calendar. Exiting.")
            return 1
        
        print("Authentication successful!")
        
        # Display the meetings
        if calendar_display.display_meetings():
            print("Calendar display updated successfully!")
        else:
            print("Failed to update calendar display")
            return 1
        
        # Put display to sleep to save power
        calendar_display.sleep_display()
        
    except KeyboardInterrupt:
        print("\nReceived interrupt signal. Cleaning up...")
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    finally:
        calendar_display.cleanup()
    
    print("Application finished")
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)