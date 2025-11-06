#!/usr/bin/python
# -*- coding:utf-8 -*-
"""
Scheduled runner for the e-paper display system with plugin rotation.
This script runs the display updates and plugin rotation at regular intervals.
"""

import os
import sys

# CRITICAL: Set up Python path BEFORE any other imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import time
import signal
import logging
from datetime import datetime

from display_manager import DisplayManager
from config import PLUGIN_CONFIG

class ScheduledRunner:
    def __init__(self):
        self.display_manager = DisplayManager(PLUGIN_CONFIG)
        self.running = True
        
        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('display_system.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logging.info(f"Received signal {signum}. Shutting down gracefully...")
        self.running = False
        
    def run_update_cycle(self):
        """Run a single update cycle"""
        try:
            logging.info(f"Update cycle started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Update the display
            success = self.display_manager.update_display()
            
            if success:
                logging.info("Display updated successfully!")
            else:
                logging.error("Failed to update display")
                
            return success
            
        except Exception as e:
            logging.error(f"Error during update cycle: {e}")
            return False
    
    def run(self):
        """Main run loop with periodic updates"""
        logging.info("Starting E-paper Display Scheduled Runner")
        logging.info(f"Plugin rotation interval: {PLUGIN_CONFIG.get('rotation_interval', 30)} seconds")
        logging.info("Press Ctrl+C to stop")
        
        # Show initial status
        status = self.display_manager.get_status()
        logging.info(f"System status: {status}")
        
        # Run initial update
        self.run_update_cycle()
        
        # Main loop - check every 30 seconds for plugin rotation and refresh
        while self.running:
            try:
                time.sleep(30)  # 30 seconds
                
                if self.running:
                    logging.info("Running scheduled display update")
                    success = self.run_update_cycle()
                    if not success:
                        logging.error("Scheduled display update failed")
                    
            except KeyboardInterrupt:
                logging.info("Received keyboard interrupt")
                break
            except Exception as e:
                logging.error(f"Unexpected error in main loop: {e}")
                time.sleep(60)  # Wait a minute before retrying
        
        # Cleanup
        logging.info("Cleaning up...")
        try:
            self.display_manager.cleanup()
        except Exception as e:
            logging.error(f"Error during cleanup: {e}")
        
        logging.info("Scheduled runner stopped")

def main():
    """Main entry point"""
    runner = ScheduledRunner()
    runner.run()
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)