"""
Multi-city timezone plugin for the e-paper display system.
"""

from datetime import datetime
import pytz
from typing import Dict, Any
from PIL import Image, ImageDraw

from plugins.base_plugin import BasePlugin


class TimezonePlugin(BasePlugin):
    """Plugin to display time in multiple cities."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.cities = config.get('cities', {
            'NYC': 'America/New_York',
            'LAX': 'America/Los_Angeles', 
            'MEL': 'Australia/Melbourne',
            'LON': 'Europe/London',
            'BLR': 'Asia/Kolkata'  # Bangalore
        })
    
    @property
    def display_name(self) -> str:
        return "World Clock"
    
    @property
    def refresh_interval(self) -> int:
        return 60  # 1 minute
    
    def generate_display(self, width: int, height: int) -> Image.Image:
        """Generate timezone display."""
        # Create image
        image = Image.new('1', (width, height), 1)  # 1-bit image, 1=white, 0=black
        draw = ImageDraw.Draw(image)
        
        # Get fonts
        title_font = self.get_font(22, bold=True)
        city_font = self.get_font(18, bold=True)
        time_font = self.get_font(16)
        date_font = self.get_font(12)
        
        y_position = 10
        
        # Draw title with header background
        header_height = 50
        draw.rectangle([(0, 0), (width, header_height)], fill=0)
        title = "🌍 World Clock"
        draw.text((15, 8), title, font=title_font, fill=1)
        
        # Add subtitle
        subtitle = "Multi-City Time Display"
        draw.text((15, 30), subtitle, font=date_font, fill=1)
        
        y_position = header_height + 20
        
        # Get current UTC time
        utc_now = datetime.now(pytz.UTC)
        
        # Calculate layout for city cards
        cities_per_row = 2
        city_width = (width - 30) // cities_per_row  # Account for margins
        row_height = 80
        
        city_list = list(self.cities.items())
        
        for i, (city_code, timezone_str) in enumerate(city_list):
            try:
                # Get timezone
                tz = pytz.timezone(timezone_str)
                local_time = utc_now.astimezone(tz)
                
                # Calculate position
                col = i % cities_per_row
                row = i // cities_per_row
                x = 15 + col * city_width
                y = y_position + row * row_height
                
                # Draw city card background
                card_width = city_width - 10
                card_height = row_height - 10
                
                # Card shadow
                draw.rectangle([
                    (x + 2, y + 2),
                    (x + card_width + 2, y + card_height + 2)
                ], outline=0, fill=None, width=1)
                
                # Main card
                draw.rectangle([
                    (x, y),
                    (x + card_width, y + card_height)
                ], outline=0, fill=1, width=2)
                
                # City name with background
                city_header_height = 25
                draw.rectangle([
                    (x + 2, y + 2),
                    (x + card_width - 2, y + city_header_height)
                ], fill=0)
                
                # City name (white text on black)
                draw.text((x + 8, y + 5), city_code, font=city_font, fill=1)
                
                # Time (large, centered)
                time_str = local_time.strftime("%H:%M")
                try:
                    time_width = draw.textlength(time_str, font=time_font)
                except AttributeError:
                    time_width = len(time_str) * 10
                
                time_x = x + (card_width - time_width) // 2
                draw.text((time_x, y + 35), time_str, font=time_font, fill=0)
                
                # Date (if different from reference)
                if i == 0:
                    base_date = local_time.date()
                else:
                    current_date = local_time.date()
                    if current_date != base_date:
                        date_str = local_time.strftime("%m/%d")
                        try:
                            date_width = draw.textlength(date_str, font=date_font)
                        except AttributeError:
                            date_width = len(date_str) * 6
                        
                        date_x = x + (card_width - date_width) // 2
                        draw.text((date_x, y + 55), date_str, font=date_font, fill=0)
                
            except Exception as e:
                # Draw error for this city
                draw.text((x + 8, y + 30), f"{city_code}: Error", font=city_font, fill=0)
        
        # Footer
        footer_y = height - 25
        draw.line([(15, footer_y - 5), (width - 15, footer_y - 5)], fill=0, width=1)
        
        update_text = f"Updated at {utc_now.strftime('%H:%M UTC')}"
        draw.text((15, footer_y), update_text, font=date_font, fill=0)
        
        return image
    
    def validate_config(self) -> bool:
        """Validate timezone configuration."""
        # Check if pytz is available and timezones are valid
        try:
            import pytz
            for city_code, timezone_str in self.cities.items():
                pytz.timezone(timezone_str)  # This will raise if invalid
            return True
        except Exception:
            return False