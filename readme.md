<p align="center">
  <img src="assets/darvas_box_header.png" alt="Darvas Box Screener Header" width="100%">
</p>

# 📈 Darvas Box Screener

> A lightning-fast, interactive stock screener based on Nicolas Darvas's Box Theory, fully integrated with Google Sheets for a seamless, live dashboard experience!

---

## 🌟 Overview

The **Darvas Box Screener** is a modernized, high-performance tool designed to identify stocks breaking out of consolidation zones (Darvas Boxes). It behaves like a live, interactive application rather than a static script. 

Instead of waiting minutes for data downloads, it uses **Zero-Wait Local Caching**. Once the day's data is fetched, subsequent scans across 500+ stocks take less than **2 seconds**!

What's more? It comes with a lightweight **Interactive Background Listener** that connects to your Google Sheet. Change your preferred window size in the sheet, and the listener instantly triggers a background recalculation, updating your entire dashboard in seconds—all without leaving your browser!

---

## 🚀 Key Features

*   **⚡ Zero-Wait Local Caching:** Downloads historical data once per day and caches it locally (`data/` folder). Subsequent runs take mere milliseconds.
*   **🔄 Interactive Google Sheets Dashboard:** Update settings directly in your Google Sheet, and watch the data update automatically in the background.
*   **📊 Multi-Tab Output:** Automatically generates segmented lists:
    *   **ALL_STOCKS:** Complete list of scanned and filtered stocks.
    *   **TOP_DARVAS:** The top 30 highest-scoring stocks.
    *   **FNO_CANDIDATES:** Filtered specifically for F&O (Futures & Options) candidates.
*   **🎯 Customizable Darvas Window:** Adjust the look-back period (e.g., 20 days, 50 days) seamlessly on the fly.

---

## 🛠️ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/Darvas-Screener.git
cd Darvas-Screener
```

### 2. Install Dependencies
Make sure you have Python installed, then run:
```bash
pip install -r requirements.txt
```

### 3. Add Google Sheets Credentials 🔑 (CRITICAL STEP)
To enable the interactive dashboard, you need to connect the screener to a Google Service Account. The `credentials.json` file is **intentionally omitted from GitHub** for security reasons.

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project and enable the **Google Sheets API** and **Google Drive API**.
3. Create a **Service Account** and generate a JSON key.
4. Rename the downloaded JSON file to `credentials.json`.
5. Place the `credentials.json` file inside the `dashboard/` folder in your project directory:
   ```text
   Darvas-Screener/
   ├── dashboard/
   │   └── credentials.json   <-- Place it here!
   ├── ...
   ```
6. Share your target Google Sheet with the email address of the service account you just created.

---

## 🎮 How to Use

### Step 1: Initialize the Day's Cache
Open your terminal or PowerShell and run the main script to seed the day's data. This takes a minute or two as it fetches data from Yahoo Finance.
```bash
python main.py
```

### Step 2: Start the Background Listener
In a separate terminal window, start the listener. **Leave this terminal open in the background.**
```bash
python listener.py
```

### Step 3: Use the Interactive Dashboard
1. Open your connected Google Sheet.
2. Go to the **Settings** tab.
3. Change the value in cell **B1** (Darvas Window Days) to your desired timeframe (e.g., from `20` to `50`).
4. The listener will detect the change within 5 seconds, recalculate using the local cache, and push the updated **ALL_STOCKS**, **TOP_DARVAS**, and **FNO_CANDIDATES** tabs immediately!

### Optional: Force Download
If you want to pull fresh afternoon prices (if you originally seeded the cache in the morning), you can force a fresh download bypassing the cache:
```bash
python main.py --force-download
```

---

## 📁 Project Structure

*   `main.py` - Core screener logic and caching engine.
*   `listener.py` - Background service that monitors Google Sheets for setting changes.
*   `darvas.py` - Darvas Box mathematical logic.
*   `indicators.py` - Technical indicator calculations.
*   `google_sheets.py` - Handles authentication and data pushing to Google Sheets.
*   `symbols/` - Directory containing the CSV of stocks to scan (e.g., `nifty500_master.csv`).
*   `data/` - Daily cache directory for Yahoo Finance data (auto-generated).
*   `dashboard/` - Holds local CSV backups and your `credentials.json`.

---

## 📝 License
This project is open-source and available under the [MIT License](LICENSE).