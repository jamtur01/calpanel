"""
Plugin manager for the e-paper display system.
Handles loading, rotating, and managing display plugins.
"""

import os
import sys
import importlib
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from PIL import Image

# CRITICAL: Set up Python path and import BasePlugin directly
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# Add plugins directory to path and import
plugins_dir = os.path.join(current_dir, 'plugins')
if plugins_dir not in sys.path:
    sys.path.insert(0, plugins_dir)

# Now import BasePlugin directly from the plugins directory
sys.path.insert(0, plugins_dir)
from base_plugin import BasePlugin


class PluginManager:
    """Manages loading and rotating through display plugins."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the plugin manager.
        
        Args:
            config: Configuration dictionary containing plugin settings
        """
        self.config = config
        self.plugins: List[BasePlugin] = []
        self.current_plugin_index = 0
        self.last_refresh = {}
        self.rotation_interval = config.get('rotation_interval', 30)  # seconds
        self.last_rotation = datetime.now()
        
        # Load plugins
        self._load_plugins()
    
    def _load_plugins(self):
        """Load all configured plugins."""
        plugin_configs = self.config.get('plugins', {})
        enabled_plugins = self.config.get('enabled_plugins', [])
        
        for plugin_name in enabled_plugins:
            try:
                plugin_config = plugin_configs.get(plugin_name, {})
                plugin = self._load_plugin(plugin_name, plugin_config)
                
                if plugin and plugin.validate_config():
                    self.plugins.append(plugin)
                    self.last_refresh[plugin.name] = datetime.min
                    logging.info(f"Loaded plugin: {plugin.display_name}")
                else:
                    logging.warning(f"Plugin {plugin_name} failed validation")
                    
            except Exception as e:
                logging.error(f"Failed to load plugin {plugin_name}: {e}")
    
    def _load_plugin(self, plugin_name: str, config: Dict[str, Any]) -> Optional[BasePlugin]:
        """
        Load a specific plugin.
        
        Args:
            plugin_name: Name of the plugin module
            config: Plugin configuration
            
        Returns:
            Loaded plugin instance or None if failed
        """
        try:
            # Import the plugin module
            module = importlib.import_module(f"{plugin_name}_plugin")
            
            # Get the plugin class (assume it's named after the module)
            class_name = ''.join(word.capitalize() for word in plugin_name.split('_')) + 'Plugin'
            plugin_class = getattr(module, class_name)
            
            # Instantiate the plugin
            return plugin_class(config)
            
        except Exception as e:
            logging.error(f"Error loading plugin {plugin_name}: {e}")
            return None
    
    def get_current_plugin(self) -> Optional[BasePlugin]:
        """Get the currently active plugin."""
        if not self.plugins:
            return None
        return self.plugins[self.current_plugin_index]
    
    def should_rotate(self) -> bool:
        """Check if it's time to rotate to the next plugin."""
        if len(self.plugins) <= 1:
            return False
            
        time_since_rotation = (datetime.now() - self.last_rotation).total_seconds()
        return time_since_rotation >= self.rotation_interval
    
    def rotate_plugin(self):
        """Rotate to the next plugin."""
        if len(self.plugins) > 1:
            self.current_plugin_index = (self.current_plugin_index + 1) % len(self.plugins)
            self.last_rotation = datetime.now()
            current = self.get_current_plugin()
            if current:
                logging.info(f"Rotated to plugin: {current.display_name}")
    
    def should_refresh_current(self) -> bool:
        """Check if the current plugin needs to refresh."""
        current = self.get_current_plugin()
        if not current:
            return False
            
        last_refresh = self.last_refresh.get(current.name, datetime.min)
        time_since_refresh = (datetime.now() - last_refresh).total_seconds()
        
        return time_since_refresh >= current.refresh_interval
    
    def generate_current_display(self, width: int, height: int) -> Optional[Image.Image]:
        """
        Generate the display for the current plugin.
        
        Args:
            width: Display width
            height: Display height
            
        Returns:
            Generated image or None if failed
        """
        current = self.get_current_plugin()
        if not current:
            return self._generate_error_display(width, height, "No plugins available")
        
        try:
            # Check if we should rotate
            if self.should_rotate():
                self.rotate_plugin()
                current = self.get_current_plugin()
            
            # Generate display
            image = current.generate_display(width, height)
            self.last_refresh[current.name] = datetime.now()
            
            return image
            
        except Exception as e:
            logging.error(f"Error generating display for {current.display_name}: {e}")
            return self._generate_error_display(width, height, f"Plugin error: {str(e)}")
    
    def _generate_error_display(self, width: int, height: int, message: str) -> Image.Image:
        """Generate an error display."""
        from PIL import ImageDraw, ImageFont
        
        image = Image.new('1', (width, height), 1)
        draw = ImageDraw.Draw(image)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
        except:
            font = ImageFont.load_default()
        
        # Draw error message
        draw.text((15, 15), "⚠️ Error", font=font, fill=0)
        draw.text((15, 45), message, font=font, fill=0)
        
        return image
    
    def get_plugin_status(self) -> Dict[str, Any]:
        """Get status information about all plugins."""
        status = {
            'total_plugins': len(self.plugins),
            'current_plugin': None,
            'plugins': []
        }
        
        current = self.get_current_plugin()
        if current:
            status['current_plugin'] = current.display_name
        
        for i, plugin in enumerate(self.plugins):
            last_refresh = self.last_refresh.get(plugin.name, datetime.min)
            status['plugins'].append({
                'name': plugin.display_name,
                'active': i == self.current_plugin_index,
                'last_refresh': last_refresh.isoformat() if last_refresh != datetime.min else None,
                'refresh_interval': plugin.refresh_interval
            })
        
        return status
    
    def cleanup(self):
        """Clean up all plugins."""
        for plugin in self.plugins:
            try:
                plugin.cleanup()
            except Exception as e:
                logging.error(f"Error cleaning up plugin {plugin.display_name}: {e}")