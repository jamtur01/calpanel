"""
Base plugin class for the e-paper display system.
All plugins must inherit from this class and implement the required methods.
"""

from abc import ABC, abstractmethod
from PIL import Image, ImageDraw, ImageFont
from typing import Dict, Any, Optional


class BasePlugin(ABC):
    """Base class for all display plugins."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the plugin with configuration.
        
        Args:
            config: Dictionary containing plugin configuration
        """
        self.config = config
        self.name = self.__class__.__name__
        
    @property
    @abstractmethod
    def display_name(self) -> str:
        """Return a human-readable name for this plugin."""
        pass
    
    @property
    @abstractmethod
    def refresh_interval(self) -> int:
        """Return the refresh interval in seconds for this plugin."""
        pass
    
    @abstractmethod
    def generate_display(self, width: int, height: int) -> Image.Image:
        """
        Generate the display image for this plugin.
        
        Args:
            width: Display width in pixels
            height: Display height in pixels
            
        Returns:
            PIL Image object ready for display
        """
        pass
    
    def get_font(self, size: int, bold: bool = False) -> ImageFont.ImageFont:
        """
        Get a font object for text rendering.
        
        Args:
            size: Font size
            bold: Whether to use bold font
            
        Returns:
            ImageFont object
        """
        try:
            if bold:
                return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
            else:
                return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
        except:
            return ImageFont.load_default()
    
    def draw_text_wrapped(self, draw: ImageDraw.ImageDraw, text: str, 
                         position: tuple, font: ImageFont.ImageFont, 
                         max_width: int, color: int = 0) -> int:
        """
        Draw text with word wrapping.
        
        Args:
            draw: ImageDraw object
            text: Text to draw
            position: (x, y) position to start drawing
            font: Font to use
            max_width: Maximum width before wrapping
            color: Text color (0 for black, 1 for white)
            
        Returns:
            Height of the drawn text
        """
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            try:
                bbox = draw.textbbox((0, 0), test_line, font=font)
                width = bbox[2] - bbox[0]
            except AttributeError:
                # Fallback for older PIL versions
                width = len(test_line) * (size // 2)
            
            if width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    # Single word is too long, force it
                    lines.append(word)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        x, y = position
        try:
            line_height = draw.textbbox((0, 0), "Ay", font=font)[3] + 2
        except AttributeError:
            line_height = font.size + 2
        
        for line in lines:
            draw.text((x, y), line, font=font, fill=color)
            y += line_height
            
        return len(lines) * line_height
    
    def validate_config(self) -> bool:
        """
        Validate the plugin configuration.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        return True
    
    def cleanup(self):
        """Cleanup any resources used by the plugin."""
        pass