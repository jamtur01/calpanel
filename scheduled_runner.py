#!/usr/bin/python
# -*- coding:utf-8 -*-
"""
Scheduled runner for the Calendar Display application
Automatically updates the display at regular intervals
"""

import time
import signal
import sys
from datetime import datetime
from calendar_display import CalendarDisplay
from waveshare_epd import epd4in2_V2
import config

class ScheduledRunner:
    def __init__(self):
        self.calendar_display = CalendarDisplay()
        self.running = True
        
        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print(f"\nReceived signal {signum}. Shutting down gracefully...")
        self.running = False
        
    def run_update_cycle(self):
        """Run a single update cycle"""
        try:
            print(f"\n{'='*50}")
            print(f"Update cycle started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*50}")
            
            # Initialize display if not already done
            if not hasattr(self.calendar_display, 'display_initialized'):
                if self.calendar_display.initialize_display():
                    self.calendar_display.display_initialized = True
                else:
                    print("Failed to initialize display")
                    return False
            
            # Authenticate if needed
            if not self.calendar_display.calendar_api.service:
                print("Authenticating with Google Calendar...")
                if not self.calendar_display.calendar_api.authenticate():
                    print("Failed to authenticate with Google Calendar")
                    return False
            
            # Update the display
            success = self.calendar_display.display_meetings()
            
            if success:
                print("Display updated successfully!")
                # Put display to sleep to save power
                self.calendar_display.sleep_display()
            else:
                print("Failed to update display")
                
            return success
            
        except Exception as e:
            print(f"Error during update cycle: {e}")
            return False
    
    def run(self):
        """Main run loop with periodic updates"""
        print("Starting Calendar Display Scheduled Runner")
        print(f"Update interval: {config.UPDATE_INTERVAL} seconds ({config.UPDATE_INTERVAL//60} minutes)")
        print("Press Ctrl+C to stop")
        
        # Run initial update
        self.run_update_cycle()
        
        # Main loop
        while self.running:
            try:
                # Wait for the update interval
                for i in range(config.UPDATE_INTERVAL):
                    if not self.running:
                        break
                    time.sleep(1)
                    
                    # Show countdown every minute
                    if i % 60 == 0 and i > 0:
                        remaining = config.UPDATE_INTERVAL - i
                        print(f"Next update in {remaining//60} minutes...")
                
                # Run update if still running
                if self.running:
                    self.run_update_cycle()
                    
            except KeyboardInterrupt:
                print("\nReceived keyboard interrupt")
                break
            except Exception as e:
                print(f"Unexpected error in main loop: {e}")
                time.sleep(60)  # Wait a minute before retrying
        
        # Cleanup
        print("Cleaning up...")
        try:
            self.calendar_display.cleanup()
        except:
            try:
                epd4in2_V2.epdconfig.module_exit(cleanup=True)
            except:
                pass
        
        print("Scheduled runner stopped")

def main():
    """Main entry point"""
    runner = ScheduledRunner()
    runner.run()
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)