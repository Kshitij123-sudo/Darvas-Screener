import pandas as pd

try:
    file_path = r"C:\Users\Kshitij\.gemini\antigravity-ide\brain\da0aab3c-1b2a-4849-b725-05d752ae79e7\.system_generated\steps\63\content.md"
    
    # Read the file, skipping the first 8 rows of metadata
    df = pd.read_csv(file_path, skiprows=8)
    
    # Format to match our script
    out_df = pd.DataFrame()
    out_df['symbol'] = df['Symbol']
    out_df['company'] = df['Company Name']
    out_df['is_fno'] = 'NO'
    
    # Save to the symbols directory
    out_df.to_csv('symbols/nifty500_master.csv', index=False)
    print(f"Successfully updated nifty500_master.csv with {len(out_df)} stocks!")
except Exception as e:
    print(f"Error: {e}")
