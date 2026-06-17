import pandas as pd

def apply_darvas_logic(df, darvas_window=20):
    """
    Applies Darvas box logic and calculates the Darvas Score.
    Assumes df already has indicators calculated from indicators.py.
    Returns the latest row data with Darvas signals and score, or None if invalid.
    """
    if df is None or len(df) == 0:
        return None
        
    latest = df.iloc[-1]
    
    high_col = f'{darvas_window}D_High'
    low_col = f'{darvas_window}D_Low'
    vol_col = f'{darvas_window}D_Avg_Vol'
    
    # Basic data checks
    if pd.isna(latest['SMA50']) or pd.isna(latest['SMA200']) or pd.isna(latest[high_col]):
        return None

    # Darvas Box definition
    box_top = latest[high_col]
    box_bottom = latest[low_col]
    
    # Current Close
    current_close = latest['Close']
    
    # Breakout Condition
    prev_box_top = df.iloc[-2][high_col] if len(df) > 1 else box_top
    is_darvas_breakout = current_close > prev_box_top
    
    # Volume Confirmation
    is_volume_breakout = latest['Volume'] > (1.5 * latest[vol_col])
    
    # Trend Filter: Close > SMA50 > SMA200
    is_uptrend = (current_close > latest['SMA50']) and (latest['SMA50'] > latest['SMA200'])
    
    # Scoring System
    score = 0
    
    # Above SMA50 = 20
    if current_close > latest['SMA50']:
        score += 20
        
    # Above SMA200 = 20
    if current_close > latest['SMA200']:
        score += 20
        
    # Near 52 Week High = 20 (Let's define "Near" as within 10% distance)
    if latest['52W_High_Dist'] <= 10.0:
        score += 20
        
    # Volume Breakout = 20
    if is_volume_breakout:
        score += 20
        
    # Darvas Breakout = 20
    if is_darvas_breakout:
        score += 20
        
    # Valid Setup according to Trend Filter
    is_valid_setup = is_uptrend
    
    result = {
        'Close': round(current_close, 2),
        f'{darvas_window}D High': round(box_top, 2),
        f'{darvas_window}D Low': round(box_bottom, 2),
        'Volume Ratio': round(latest['Vol_Ratio'], 2),
        '52W High Distance': round(latest['52W_High_Dist'], 2),
        'Darvas Breakout': 'YES' if is_darvas_breakout else 'NO',
        'Darvas Score': score,
        'Valid Setup': is_valid_setup
    }
    
    return result
