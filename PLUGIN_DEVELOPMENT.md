# Plugin Development Guide

This guide explains how to create custom plugins for the e-paper display system.

## Overview

The e-paper display system uses a plugin architecture that allows you to create custom content displays that rotate automatically. Each plugin generates a full-screen image that gets displayed on the e-paper screen.

## Plugin Structure

All plugins must inherit from `BasePlugin` and implement the required methods.

### Required Methods

#### `display_name` (property)
Returns a human-readable name for your plugin.

```python
@property
def display_name(self) -> str:
    return "My Custom Plugin"
```

#### `refresh_interval` (property)
Returns how often the plugin should refresh in seconds.

```python
@property
def refresh_interval(self) -> int:
    return 300  # 5 minutes
```

#### `generate_display(width, height)`
Generates the display image for your plugin.

```python
def generate_display(self, width: int, height: int) -> Image.Image:
    # Create your display content here
    image = Image.new('1', (width, height), 1)  # White background
    draw = ImageDraw.Draw(image)
    
    # Add your content...
    
    return image
```

### Optional Methods

#### `validate_config()`
Validates your plugin's configuration. Return `True` if valid, `False` otherwise.

#### `cleanup()`
Called when the plugin is shut down. Use this to clean up resources.

## Helper Methods

The `BasePlugin` class provides several helper methods:

### `get_font(size, bold=False)`
Gets a font for text rendering:

```python
title_font = self.get_font(22, bold=True)
content_font = self.get_font(14)
```

### `draw_text_wrapped(draw, text, position, font, max_width, color=0)`
Draws text with automatic word wrapping:

```python
height = self.draw_text_wrapped(
    draw, long_text, (15, y_position), font, width - 30
)
```

## Creating a New Plugin

1. **Create a new file** in the `plugins/` directory (e.g., `my_plugin.py`)

2. **Import required modules**:
```python
from typing import Dict, Any
from PIL import Image, ImageDraw
from plugins.base_plugin import BasePlugin
```

3. **Create your plugin class**:
```python
class MyPlugin(BasePlugin):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Initialize your plugin settings
    
    @property
    def display_name(self) -> str:
        return "My Plugin"
    
    @property 
    def refresh_interval(self) -> int:
        return 300
    
    def generate_display(self, width: int, height: int) -> Image.Image:
        # Create your display
        pass
```

4. **Add to plugin manager** by updating the `AVAILABLE_PLUGINS` in your configuration.

## Display Guidelines

### Image Format
- **Mode**: '1' (1-bit black and white)
- **Background**: 1 (white)
- **Text/Graphics**: 0 (black)

### Dimensions
- **Width**: 400 pixels
- **Height**: 300 pixels (for 4.2" Waveshare display)

### Layout Tips
- Leave 15px margins on all sides
- Use different font sizes for hierarchy (22px titles, 14px content)
- Test text wrapping for long content
- Consider the low refresh rate - avoid frequent updates

### Design Patterns
Most plugins follow this structure:

```python
def generate_display(self, width: int, height: int) -> Image.Image:
    # Create image
    image = Image.new('1', (width, height), 1)
    draw = ImageDraw.Draw(image)
    
    # Header with dark background
    header_height = 50
    draw.rectangle([(0, 0), (width, header_height)], fill=0)
    draw.text((15, 8), "Plugin Title", font=title_font, fill=1)
    draw.text((15, 30), "Subtitle", font=small_font, fill=1)
    
    # Content area
    y_position = header_height + 20
    # ... add your content ...
    
    # Footer
    footer_y = height - 25
    draw.line([(15, footer_y - 5), (width - 15, footer_y - 5)], fill=0, width=1)
    draw.text((15, footer_y), "Status info", font=small_font, fill=0)
    
    return image
```

## Configuration

Add your plugin configuration to the main config:

```python
PLUGIN_CONFIG = {
    'enabled_plugins': ['my_plugin'],
    'plugins': {
        'my_plugin': {
            'api_key': 'your_api_key',
            'custom_setting': 'value'
        }
    }
}
```

Access in your plugin:
```python
def __init__(self, config: Dict[str, Any]):
    super().__init__(config)
    self.api_key = config.get('api_key', '')
```

## Example Plugins

See the included plugins for examples:

- **`calendar_plugin.py`**: Displays Google Calendar events
- **`timezone_plugin.py`**: Shows time in multiple cities  
- **`weather_plugin.py`**: Current and forecasted weather
- **`template_plugin.py`**: Starting template for new plugins

## Error Handling

Always handle errors gracefully:

```python
try:
    # Your plugin logic
    data = fetch_external_data()
except Exception as e:
    # Draw error message on display
    draw.text((15, 50), f"Error: {str(e)}", font=font, fill=0)
    return image
```

## Testing

Test your plugin independently:

```python
if __name__ == "__main__":
    config = {'api_key': 'test'}
    plugin = MyPlugin(config)
    
    if plugin.validate_config():
        image = plugin.generate_display(400, 300)
        image.save('test_output.png')
    else:
        print("Configuration invalid")
```

## Best Practices

1. **Keep it simple**: E-paper displays have limited resolution and refresh slowly
2. **Handle failures**: External APIs may be unavailable
3. **Respect refresh intervals**: Don't update too frequently
4. **Test thoroughly**: Test with various data conditions
5. **Document configuration**: Make it clear what settings are needed
6. **Clean up resources**: Implement `cleanup()` if you use external resources

## Troubleshooting

### Plugin not loading
- Check that your class inherits from `BasePlugin`
- Verify all required methods are implemented
- Check for syntax errors in your plugin file

### Display issues  
- Ensure image mode is '1' (1-bit)
- Use correct colors (0=black, 1=white)
- Test text wrapping with long content
- Verify font availability

### Configuration problems
- Implement `validate_config()` to catch issues early
- Provide sensible defaults for optional settings
- Log configuration errors for debugging

## API Integration Examples

### REST API with JSON
```python
import requests

def fetch_data(self):
    response = requests.get(self.api_url, timeout=10)
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"API error: {response.status_code}")
```

### File-based data
```python
import json

def load_data(self):
    try:
        with open(self.data_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
```

### System commands
```python
import subprocess

def get_system_info(self):
    result = subprocess.run(['uptime'], capture_output=True, text=True)
    return result.stdout.strip()
```

## Advanced Features

### Caching
```python
import time

def __init__(self, config):
    super().__init__(config)
    self.cache = {}
    self.cache_timeout = 300  # 5 minutes

def get_cached_data(self, key):
    if key in self.cache:
        data, timestamp = self.cache[key]
        if time.time() - timestamp < self.cache_timeout:
            return data
    return None

def set_cache(self, key, data):
    self.cache[key] = (data, time.time())
```

### Configuration validation
```python
def validate_config(self) -> bool:
    required_keys = ['api_key', 'endpoint']
    for key in required_keys:
        if not self.config.get(key):
            logging.error(f"Missing required config: {key}")
            return False
    
    # Validate URL format
    import re
    url_pattern = r'^https?://.+'
    if not re.match(url_pattern, self.config.get('endpoint', '')):
        logging.error("Invalid endpoint URL")
        return False
    
    return True
```

## Publishing Your Plugin

1. Test thoroughly with different data conditions
2. Add comprehensive error handling
3. Document configuration requirements
4. Provide example configuration
5. Include usage instructions
6. Consider contributing back to the main project