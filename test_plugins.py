#!/usr/bin/env python3
"""
Test script for the plugin system.
Tests each plugin individually and the plugin manager.
"""

import os
import sys

# CRITICAL: Set up Python path BEFORE any other imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import logging

from config import PLUGIN_CONFIG
from plugin_manager import PluginManager

def setup_logging():
    """Set up logging for testing."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

def test_individual_plugins():
    """Test each plugin individually."""
    print("Testing individual plugins:")
    print("=" * 50)
    
    # Test calendar plugin
    try:
        print("\nTesting Calendar Plugin...")
        from plugins.calendar_plugin import CalendarPlugin
        config = PLUGIN_CONFIG['plugins'].get('calendar', {})
        plugin = CalendarPlugin(config)
        
        print(f"  Configuration valid: {plugin.validate_config()}")
        print(f"  Display name: {plugin.display_name}")
        print(f"  Refresh interval: {plugin.refresh_interval}s")
        
        image = plugin.generate_display(400, 300)
        if image:
            image.save('test_calendar_plugin.png')
            print("  Display generation: ✓")
            print("  Test image saved: test_calendar_plugin.png")
        else:
            print("  Display generation: ✗")
            
    except Exception as e:
        print(f"  ERROR: {e}")
    
    # Test timezone plugin
    try:
        print("\nTesting Timezone Plugin...")
        from plugins.timezone_plugin import TimezonePlugin
        config = PLUGIN_CONFIG['plugins'].get('timezone', {})
        plugin = TimezonePlugin(config)
        
        print(f"  Configuration valid: {plugin.validate_config()}")
        print(f"  Display name: {plugin.display_name}")
        print(f"  Refresh interval: {plugin.refresh_interval}s")
        
        image = plugin.generate_display(400, 300)
        if image:
            image.save('test_timezone_plugin.png')
            print("  Display generation: ✓")
            print("  Test image saved: test_timezone_plugin.png")
        else:
            print("  Display generation: ✗")
            
    except Exception as e:
        print(f"  ERROR: {e}")
    
    # Test weather plugin
    try:
        print("\nTesting Weather Plugin...")
        from plugins.weather_plugin import WeatherPlugin
        config = PLUGIN_CONFIG['plugins'].get('weather', {})
        plugin = WeatherPlugin(config)
        
        print(f"  Configuration valid: {plugin.validate_config()}")
        print(f"  Display name: {plugin.display_name}")
        print(f"  Refresh interval: {plugin.refresh_interval}s")
        
        image = plugin.generate_display(400, 300)
        if image:
            image.save('test_weather_plugin.png')
            print("  Display generation: ✓")
            print("  Test image saved: test_weather_plugin.png")
        else:
            print("  Display generation: ✗")
            
    except Exception as e:
        print(f"  ERROR: {e}")
    
    # Test template plugin
    try:
        print("\nTesting Template Plugin...")
        from plugins.template_plugin import TemplatePlugin
        config = {}
        plugin = TemplatePlugin(config)
        
        print(f"  Configuration valid: {plugin.validate_config()}")
        print(f"  Display name: {plugin.display_name}")
        print(f"  Refresh interval: {plugin.refresh_interval}s")
        
        image = plugin.generate_display(400, 300)
        if image:
            image.save('test_template_plugin.png')
            print("  Display generation: ✓")
            print("  Test image saved: test_template_plugin.png")
        else:
            print("  Display generation: ✗")
            
    except Exception as e:
        print(f"  ERROR: {e}")

def test_plugin_manager():
    """Test the plugin manager."""
    print("\n" + "=" * 50)
    print("Testing Plugin Manager:")
    print("=" * 50)
    
    try:
        manager = PluginManager(PLUGIN_CONFIG)
        
        print(f"  Loaded plugins: {len(manager.plugins)}")
        
        # Test status
        status = manager.get_plugin_status()
        print(f"  Plugin status: {status}")
        
        # Test display generation
        image = manager.generate_current_display(400, 300)
        if image:
            image.save("test_manager_display.png")
            print("  Manager display test: ✓")
            print("  Test image saved: test_manager_display.png")
        else:
            print("  Manager display test: ✗")
        
        # Test rotation if multiple plugins
        if len(manager.plugins) > 1:
            current_before = manager.get_current_plugin()
            manager.rotate_plugin()
            current_after = manager.get_current_plugin()
            
            print(f"  Rotation test: {'✓' if current_before != current_after else '✗'}")
        else:
            print("  Rotation test: Skipped (only one plugin)")
        
        manager.cleanup()
        print("  Cleanup: ✓")
        
    except Exception as e:
        print(f"  ERROR: {e}")

def main():
    """Main test function."""
    setup_logging()
    
    print("Plugin System Test Suite")
    print("=" * 50)
    
    test_individual_plugins()
    test_plugin_manager()
    
    print("\n" + "=" * 50)
    print("Test completed! Check generated PNG files to verify display output.")
    print("Note: Some plugins may show errors if API keys are not configured.")
    print("\nTo configure the weather plugin, add your OpenWeatherMap API key to config.py:")
    print("PLUGIN_CONFIG['plugins']['weather']['api_key'] = 'your_api_key_here'")

if __name__ == "__main__":
    main()