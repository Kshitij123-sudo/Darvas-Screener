import pandas as pd
import yfinance as yf
import time
from indicators import add_indicators
from darvas import apply_darvas_logic
from google_sheets import update_dashboard
import os
from datetime import datetime

def load_symbols(filepath='symbols/nifty500_master.csv'):
    """Loads the master list of symbols."""
    try:
        df = pd.read_csv(filepath)
        return df
    except FileNotFoundError:
        print(f"Error: Could not find {filepath}.")
        return None

def download_data(symbol, days=300, force_download=False):
    """Downloads historical data from Yahoo Finance, or loads from cache."""
    today_str = datetime.now().strftime('%Y-%m-%d')
    cache_dir = 'data'
    os.makedirs(cache_dir, exist_ok=True)
    cache_file = os.path.join(cache_dir, f"{symbol}_{today_str}.csv")
    
    if not force_download and os.path.exists(cache_file):
        try:
            df = pd.read_csv(cache_file, index_col=0, parse_dates=True)
            if not df.empty:
                return df
        except Exception:
            pass
            
    try:
        # Append .NS for NSE stocks if not present
        ticker = symbol if symbol.endswith('.NS') else f"{symbol}.NS"
        df = yf.download(ticker, period=f"{days}d", progress=False)
        if df.empty:
            return None
        # Handle yfinance multi-index columns if present
        if isinstance(df.columns, pd.MultiIndex):
             # Keep only the first level if multi-index is present
             df.columns = df.columns.get_level_values(0)
             
        # Drop rows where 'Close' is NaN (happens for today's incomplete data in yfinance)
        df = df.dropna(subset=['Close'])
        
        # Save to cache
        df.to_csv(cache_file)
        
        return df
    except Exception as e:
        print(f"Error downloading data for {symbol}: {e}")
        return None

def run_screener(darvas_window, force_download=False):
    import argparse
    from google_sheets import get_darvas_window_from_sheet
    
    parser = argparse.ArgumentParser(description='Darvas Box Screener')
    parser.add_argument('--window', type=int, default=None, help='Darvas Box window size in days')
    args = parser.parse_args()
    
    if args.window:
        darvas_window = args.window
        print(f"Starting Darvas Box Screener with {darvas_window}-day window (from command line)...")
    else:
        print("Checking Google Sheets for custom window setting...")
        darvas_window = get_darvas_window_from_sheet()
        print(f"Starting Darvas Box Screener with {darvas_window}-day window (from Google Sheets)...")
    
    # 1. Load Symbols
    symbols_df = load_symbols()
    if symbols_df is None:
        return
        
    print(f"Loaded {len(symbols_df)} symbols for scanning.")
    
    results = []
    failed_symbols = []
    
    # 2. Process Each Symbol
    for index, row in symbols_df.iterrows():
        symbol = row['symbol']
        is_fno = row['is_fno']
        print(f"Processing {symbol} ({index+1}/{len(symbols_df)})...", end="\r")
        
        # Download Data (Ensure we download enough days for the window)
        days_to_download = max(300, darvas_window + 200)
        
        # determine if we are downloading or using cache to decide whether to sleep
        today_str = datetime.now().strftime('%Y-%m-%d')
        is_cached = os.path.exists(os.path.join('data', f"{symbol}_{today_str}.csv"))
        
        df = download_data(symbol, days=days_to_download, force_download=force_download)
        if df is None:
            failed_symbols.append(symbol)
            continue
            
        # Calculate Indicators
        df = add_indicators(df, darvas_window)
        if df is None:
            failed_symbols.append(symbol)
            continue
            
        # Apply Darvas Logic
        darvas_result = apply_darvas_logic(df, darvas_window)
        if darvas_result is None:
            continue
            
        # Format result
        result_row = {
            'Symbol': symbol,
            'F&O': is_fno,
            'Close': darvas_result['Close'],
            f'{darvas_window}D High': darvas_result[f'{darvas_window}D High'],
            f'{darvas_window}D Low': darvas_result[f'{darvas_window}D Low'],
            'Volume Ratio': darvas_result['Volume Ratio'],
            '52W High Distance': darvas_result['52W High Distance'],
            'Darvas Breakout': darvas_result['Darvas Breakout'],
            'Darvas Score': darvas_result['Darvas Score']
        }
        results.append(result_row)
        
        
        # Polite delay to avoid yfinance rate limits (only if we actually hit network)
        if force_download or not is_cached:
            time.sleep(0.1)

    print("\nScanning complete!")
    
    if failed_symbols:
        print(f"Failed to process {len(failed_symbols)} symbols: {failed_symbols[:5]}...")

    if not results:
        print("No stocks met the criteria today.")
        return

    # 3. Create Final Dataframe
    final_df = pd.DataFrame(results)
    
    # Sort by Darvas Score descending
    final_df = final_df.sort_values(by='Darvas Score', ascending=False).reset_index(drop=True)
    
    # Add Rank column
    final_df.insert(0, 'Rank', range(1, len(final_df) + 1))
    
    # 4. Generate Dataframes for Dashboard
    # ALL_STOCKS: All scanned and filtered stocks
    df_all = final_df.copy()
    
    # TOP_DARVAS: Top 30 ranked stocks
    df_top = final_df.head(30).copy()
    
    # FNO_CANDIDATES: Only F&O stocks sorted by score
    df_fno = final_df[final_df['F&O'].str.upper() == 'YES'].copy()
    df_fno['Rank'] = range(1, len(df_fno) + 1) # Reset rank for FNO
    
    # Save local CSVs as backup
    os.makedirs('dashboard', exist_ok=True)
    df_all.to_csv('dashboard/all_stocks.csv', index=False)
    df_top.to_csv('dashboard/top_darvas.csv', index=False)
    df_fno.to_csv('dashboard/fno_candidates.csv', index=False)
    print("Local CSV backups saved in 'dashboard/' directory.")
    
    # 5. Update Google Sheets
    print("Attempting to update Google Sheets dashboard...")
    update_dashboard(df_all, df_top, df_fno)

def main():
    import argparse
    from google_sheets import get_darvas_window_from_sheet
    
    parser = argparse.ArgumentParser(description='Darvas Box Screener')
    parser.add_argument('--window', type=int, default=None, help='Darvas Box window size in days')
    parser.add_argument('--force-download', action='store_true', help='Force re-download of data, ignoring local cache')
    args = parser.parse_args()
    
    if args.window:
        darvas_window = args.window
        print(f"Starting Darvas Box Screener with {darvas_window}-day window (from command line)...")
    else:
        print("Checking Google Sheets for custom window setting...")
        darvas_window = get_darvas_window_from_sheet()
        print(f"Starting Darvas Box Screener with {darvas_window}-day window (from Google Sheets)...")
        
    run_screener(darvas_window, force_download=args.force_download)

if __name__ == "__main__":
    main()
