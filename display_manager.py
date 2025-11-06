"""
Main display manager that coordinates the plugin system with the e-paper display.
"""

import os
import sys

# CRITICAL: Set up Python path BEFORE any other imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import logging
from PIL import Image
from datetime import datetime

# Import local modules
from config import DISPLAY_WIDTH, DISPLAY_HEIGHT
from plugin_manager import PluginManager

# Try to import the e-paper display module
try:
    from waveshare_epd import epd4in2_V2
    EPD_AVAILABLE = True
except ImportError:
    EPD_AVAILABLE = False
    logging.warning("E-paper display module not available - running in simulation mode")


class DisplayManager:
    """Manages the e-paper display and plugin rotation."""
    
    def __init__(self, plugin_config):
        """Initialize the display manager."""
        self.plugin_manager = PluginManager(plugin_config)
        self.epd = None
        
        if EPD_AVAILABLE:
            try:
                self.epd = epd4in2_V2.EPD()
                self.epd.init()
                logging.info("E-paper display initialized")
            except Exception as e:
                logging.error(f"Failed to initialize e-paper display: {e}")
                self.epd = None
    
    def update_display(self):
        """Update the e-paper display with current plugin content."""
        try:
            # Generate the current display
            image = self.plugin_manager.generate_current_display(DISPLAY_WIDTH, DISPLAY_HEIGHT)
            
            if image is None:
                logging.error("Failed to generate display image")
                return False
            
            # Display on e-paper if available
            if self.epd:
                try:
                    self.epd.display(self.epd.getbuffer(image))
                    logging.info("Display updated successfully")
                except Exception as e:
                    logging.error(f"Failed to update e-paper display: {e}")
                    return False
            else:
                # Save to file for testing/debugging
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"display_output_{timestamp}.png"
                image.save(filename)
                logging.info(f"Display saved to {filename} (simulation mode)")
            
            return True
            
        except Exception as e:
            logging.error(f"Error updating display: {e}")
            return False
    
    def get_status(self):
        """Get status information about the display system."""
        status = {
            'epd_available': EPD_AVAILABLE,
            'epd_initialized': self.epd is not None,
            'timestamp': datetime.now().isoformat()
        }
        
        # Add plugin status
        status.update(self.plugin_manager.get_plugin_status())
        
        return status
    
    def cleanup(self):
        """Clean up resources."""
        try:
            self.plugin_manager.cleanup()
            
            if self.epd:
                self.epd.sleep()
                logging.info("E-paper display put to sleep")
                
        except Exception as e:
            logging.error(f"Error during cleanup: {e}")


def main():
    """Main function for testing the display manager."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Import plugin config
    from config import PLUGIN_CONFIG
    
    display_manager = DisplayManager(PLUGIN_CONFIG)
    
    try:
        # Show status
        status = display_manager.get_status()
        logging.info(f"Display Manager Status: {status}")
        
        # Update display
        success = display_manager.update_display()
        if success:
            logging.info("Display update completed")
        else:
            logging.error("Display update failed")
            
    except KeyboardInterrupt:
        logging.info("Interrupted by user")
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
    finally:
        display_manager.cleanup()


if __name__ == "__main__":
    main()