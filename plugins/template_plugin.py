"""
Template plugin for the e-paper display system.
Use this as a starting point for creating new plugins.
"""

from typing import Dict, Any
from PIL import Image, ImageDraw

from plugins.base_plugin import BasePlugin


class TemplatePlugin(BasePlugin):
    """Template plugin - customize this for your needs."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize your plugin with configuration.
        
        Args:
            config: Dictionary containing plugin configuration
                   Add your custom config keys here
        """
        super().__init__(config)
        
        # Example configuration options
        self.custom_setting = config.get('custom_setting', 'default_value')
        self.another_setting = config.get('another_setting', 42)
    
    @property
    def display_name(self) -> str:
        """Return a human-readable name for your plugin."""
        return "Template Plugin"
    
    @property
    def refresh_interval(self) -> int:
        """
        Return how often this plugin should refresh in seconds.
        
        Examples:
        - 60: Every minute
        - 300: Every 5 minutes  
        - 3600: Every hour
        """
        return 300  # 5 minutes
    
    def generate_display(self, width: int, height: int) -> Image.Image:
        """
        Generate the display image for this plugin.
        
        This is where you create your custom display content.
        
        Args:
            width: Display width in pixels (typically 400)
            height: Display height in pixels (typically 300)
            
        Returns:
            PIL Image object ready for display on e-paper
        """
        # Create a new image with white background
        image = Image.new('1', (width, height), 1)  # 1 = white
        draw = ImageDraw.Draw(image)
        
        # Get fonts (use helper method from base class)
        title_font = self.get_font(22, bold=True)
        content_font = self.get_font(14)
        small_font = self.get_font(10)
        
        y_position = 10
        
        # Draw header with background
        header_height = 50
        draw.rectangle([(0, 0), (width, header_height)], fill=0)
        title = "🔧 Template Plugin"
        draw.text((15, 8), title, font=title_font, fill=1)  # 1 = white text
        
        subtitle = "Customize this template"
        draw.text((15, 30), subtitle, font=small_font, fill=1)
        
        y_position = header_height + 20
        
        # Draw some example content
        content_lines = [
            "This is a template plugin.",
            f"Custom setting: {self.custom_setting}",
            f"Another setting: {self.another_setting}",
            "",
            "Replace this content with your own!"
        ]
        
        for line in content_lines:
            if line:  # Skip empty lines
                draw.text((15, y_position), line, font=content_font, fill=0)  # 0 = black
            y_position += 20
        
        # Example of using text wrapping helper
        y_position += 10
        long_text = "This is an example of how to wrap long text that might not fit on a single line using the built-in helper method."
        text_height = self.draw_text_wrapped(
            draw, long_text, (15, y_position), content_font, width - 30
        )
        y_position += text_height + 10
        
        # Footer
        footer_y = height - 25
        draw.line([(15, footer_y - 5), (width - 15, footer_y - 5)], fill=0, width=1)
        
        from datetime import datetime
        update_text = f"Updated at {datetime.now().strftime('%I:%M %p')}"
        draw.text((15, footer_y), update_text, font=small_font, fill=0)
        
        return image
    
    def validate_config(self) -> bool:
        """
        Validate your plugin's configuration.
        
        Return True if configuration is valid, False otherwise.
        This is called before the plugin is used.
        """
        # Add your validation logic here
        # For example, check if required API keys exist,
        # validate URLs, check file permissions, etc.
        
        if not isinstance(self.custom_setting, str):
            return False
            
        if not isinstance(self.another_setting, int):
            return False
            
        return True
    
    def cleanup(self):
        """
        Clean up any resources used by your plugin.
        
        This is called when the plugin is being shut down.
        Use this to close files, network connections, etc.
        """
        # Add cleanup code here if needed
        pass