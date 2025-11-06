"""
Weather plugin for the e-paper display system.
Displays current and forecasted weather for a specific location.
"""

import requests
from datetime import datetime
from typing import Dict, Any
from PIL import Image, ImageDraw
import logging

from plugins.base_plugin import BasePlugin


class WeatherPlugin(BasePlugin):
    """Plugin to display weather information."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.zip_code = config.get('zip_code', '11201')
        self.api_key = config.get('api_key', '')
        self.units = 'metric'  # Always Celsius as requested
        
    @property
    def display_name(self) -> str:
        return "Weather"
    
    @property
    def refresh_interval(self) -> int:
        return 1800  # 30 minutes
    
    def get_weather_data(self) -> Dict[str, Any]:
        """Fetch weather data from OpenWeatherMap API."""
        if not self.api_key:
            raise Exception("No API key configured for weather")
            
        base_url = "http://api.openweathermap.org/data/2.5"
        
        # Get current weather
        current_url = f"{base_url}/weather"
        current_params = {
            'zip': f"{self.zip_code},US",
            'appid': self.api_key,
            'units': self.units
        }
        
        # Get forecast
        forecast_url = f"{base_url}/forecast"
        forecast_params = {
            'zip': f"{self.zip_code},US",
            'appid': self.api_key,
            'units': self.units
        }
        
        current_response = requests.get(current_url, params=current_params, timeout=10)
        forecast_response = requests.get(forecast_url, params=forecast_params, timeout=10)
        
        if current_response.status_code != 200:
            raise Exception(f"Weather API error: {current_response.status_code}")
            
        if forecast_response.status_code != 200:
            raise Exception(f"Forecast API error: {forecast_response.status_code}")
            
        return {
            'current': current_response.json(),
            'forecast': forecast_response.json()
        }
    
    def get_weather_icon(self, condition: str) -> str:
        """Get emoji icon for weather condition."""
        condition_icons = {
            'clear sky': '☀️',
            'few clouds': '🌤️',
            'scattered clouds': '⛅',
            'broken clouds': '☁️',
            'overcast clouds': '☁️',
            'shower rain': '🌦️',
            'rain': '🌧️',
            'thunderstorm': '⛈️',
            'snow': '❄️',
            'mist': '🌫️',
            'fog': '🌫️'
        }
        return condition_icons.get(condition.lower(), '🌤️')
    
    def generate_display(self, width: int, height: int) -> Image.Image:
        """Generate weather display."""
        # Create image
        image = Image.new('1', (width, height), 1)  # 1-bit image, 1=white, 0=black
        draw = ImageDraw.Draw(image)
        
        # Get fonts
        title_font = self.get_font(22, bold=True)
        temp_font = self.get_font(28, bold=True)
        label_font = self.get_font(14)
        forecast_font = self.get_font(12)
        small_font = self.get_font(10)
        
        y_position = 10
        
        # Draw header
        header_height = 50
        draw.rectangle([(0, 0), (width, header_height)], fill=0)
        title = f"🌤️ Weather - {self.zip_code}"
        draw.text((15, 8), title, font=title_font, fill=1)
        
        # Add subtitle
        subtitle = "Current & 3-Day Forecast"
        draw.text((15, 30), subtitle, font=small_font, fill=1)
        
        y_position = header_height + 15
        
        try:
            weather_data = self.get_weather_data()
            current = weather_data['current']
            forecast = weather_data['forecast']
            
            # Current weather section
            temp = round(current['main']['temp'])
            feels_like = round(current['main']['feels_like'])
            description = current['weather'][0]['description']
            humidity = current['main']['humidity']
            
            # Current temperature card
            card_height = 80
            draw.rectangle([(10, y_position), (width-10, y_position + card_height)], outline=0, fill=1, width=2)
            
            # Temperature (large)
            temp_text = f"{temp}°C"
            try:
                temp_width = draw.textlength(temp_text, font=temp_font)
            except AttributeError:
                temp_width = len(temp_text) * 15
            
            temp_x = 20
            draw.text((temp_x, y_position + 15), temp_text, font=temp_font, fill=0)
            
            # Current conditions (right side)
            details_x = temp_x + temp_width + 20
            draw.text((details_x, y_position + 10), description.title(), font=label_font, fill=0)
            draw.text((details_x, y_position + 28), f"Feels like {feels_like}°C", font=small_font, fill=0)
            draw.text((details_x, y_position + 44), f"Humidity {humidity}%", font=small_font, fill=0)
            
            y_position += card_height + 15
            
            # Forecast header
            draw.text((15, y_position), "3-Day Forecast:", font=label_font, fill=0)
            y_position += 25
            
            # Process forecast data (every 8th item ≈ daily forecast)
            forecast_items = forecast['list'][::8][:3]  # Next 3 days
            
            for i, item in enumerate(forecast_items):
                if y_position + 35 > height - 25:
                    break
                    
                date_obj = datetime.fromtimestamp(item['dt'])
                day_name = date_obj.strftime("%a")
                temp_day = round(item['main']['temp'])
                desc = item['weather'][0]['description']
                
                # Forecast card
                card_y = y_position
                card_height = 30
                draw.rectangle([(15, card_y), (width-15, card_y + card_height)], outline=0, fill=1, width=1)
                
                # Day name
                draw.text((20, card_y + 8), f"{day_name}:", font=forecast_font, fill=0)
                
                # Temperature
                temp_text = f"{temp_day}°C"
                draw.text((80, card_y + 8), temp_text, font=forecast_font, fill=0)
                
                # Description (truncated if needed)
                desc_text = desc.title()[:20] + "..." if len(desc) > 20 else desc.title()
                draw.text((140, card_y + 8), desc_text, font=forecast_font, fill=0)
                
                y_position += card_height + 5
                    
        except Exception as e:
            logging.error(f"Error getting weather data: {e}")
            error_text = f"Weather unavailable: {str(e)[:30]}..."
            self.draw_text_wrapped(draw, error_text, (15, y_position), label_font, width - 30)
        
        # Footer
        footer_y = height - 25
        draw.line([(15, footer_y - 5), (width - 15, footer_y - 5)], fill=0, width=1)
        
        update_text = f"Updated at {datetime.now().strftime('%I:%M %p')}"
        draw.text((15, footer_y), update_text, font=small_font, fill=0)
        
        return image
    
    def validate_config(self) -> bool:
        """Validate weather configuration."""
        if not self.api_key:
            logging.warning("Weather plugin: No API key configured")
            return False
        return True