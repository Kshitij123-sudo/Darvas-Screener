Darvas Screener Architecture & Walkthrough
The Darvas Screener has been fully modernized. It now behaves like a lightning-fast interactive application rather than a slow, static script!

What We Achieved
1. Zero-Wait Local Caching
Instead of downloading 300+ days of data for 504 stocks directly from Yahoo Finance every single time the script runs (which takes 2-3 minutes), main.py now implements smart daily caching.

How it works: When data is fetched, it is saved as a CSV file in the data/ folder, stamped with today's date.
The Result: The first run of the day downloads the data. Every subsequent run that day reads the local data in milliseconds. Scanning all 504 stocks now takes less than 2 seconds.
2. The Interactive Background Listener
We have completely detached the calculation engine from the data fetcher by introducing listener.py.

How it works: This lightweight script connects to your Google Sheet and quietly checks the Settings tab every 5 seconds.
The Result: When you type a new window size in cell B1 of the Google Sheet, the listener detects the change, triggers the screener (which instantly reads the local cache), calculates the new Darvas Boxes, and pushes the updated data back to Google Sheets.
This creates a seamless, interactive dashboard experience without ever leaving your browser!

TIP

To start your day:

Open PowerShell and run: python main.py (This seeds the cache for the day).
Then run: python listener.py (Leave this terminal window open in the background).
Open your Google Sheet, change the value in the Settings tab, and watch the other tabs update a few seconds later!
NOTE

If you ever want to force a fresh pull of data from Yahoo Finance (for example, to get updated afternoon prices if you seeded the cache in the morning), you can force it by running: python main.py --force-download