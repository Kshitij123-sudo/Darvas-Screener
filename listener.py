import time
from google_sheets import get_darvas_window_from_sheet
from main import run_screener

def start_listener():
    print("Starting background listener...")
    print("Waiting for changes to 'Settings' tab in Google Sheets...")
    
    # Initialize with the current window value
    current_window = get_darvas_window_from_sheet()
    print(f"Current window is set to: {current_window} days.")
    print("To stop the listener, press Ctrl+C")
    
    try:
        while True:
            # Poll Google Sheets every 5 seconds
            time.sleep(5)
            
            # Read the value from Google Sheets
            new_window = get_darvas_window_from_sheet()
            
            # If the value has changed, trigger the screener!
            if new_window != current_window:
                print(f"\n[!] Detected setting change! Old: {current_window}, New: {new_window}")
                print(f"Triggering instant dashboard update...")
                
                # Run the screener with the new window (using fast local cache)
                run_screener(new_window, force_download=False)
                
                # Update our tracked window value
                current_window = new_window
                print("\nWaiting for changes to 'Settings' tab in Google Sheets...")
                
    except KeyboardInterrupt:
        print("\nListener stopped by user.")

if __name__ == "__main__":
    start_listener()
