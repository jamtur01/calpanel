#!/usr/bin/python
# -*- coding:utf-8 -*-
"""
Legacy wrapper for calendar display functionality.
This file now uses the new plugin system for backward compatibility.
"""

import sys
import logging
from display_manager import DisplayManager
from config import PLUGIN_CONFIG

def main():
    """Main application entry point - now uses plugin system"""
    print("Starting Calendar Display Application (Plugin System)")
    print("=" * 40)
    
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Create a calendar-only configuration
    calendar_only_config = {
        'rotation_interval': 300,  # 5 minutes (won't rotate with single plugin)
        'enabled_plugins': ['calendar'],
        'plugins': PLUGIN_CONFIG['plugins']
    }
    
    display_manager = DisplayManager(calendar_only_config)
    
    try:
        # Show status
        status = display_manager.get_status()
        logging.info(f"Display Manager Status: {status}")
        
        # Update display
        success = display_manager.update_display()
        if success:
            logging.info("Calendar display updated successfully!")
        else:
            logging.error("Failed to update calendar display")
            return 1
        
    except KeyboardInterrupt:
        logging.info("Interrupted by user")
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        return 1
    finally:
        display_manager.cleanup()
    
    logging.info("Application finished")
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)