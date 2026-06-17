import pandas as pd
import numpy as np

def calculate_sma(series, window):
    """Calculates Simple Moving Average."""
    return series.rolling(window=window).mean()

def add_indicators(df, darvas_window=20):
    """
    Calculates technical indicators for a given dataframe of a single stock.
    Expects dataframe to have 'Close', 'High', 'Low', 'Volume' columns.
    """
    if len(df) < 200:
        # Not enough data for 200 SMA
        return None
    
    # 50 Day Moving Average
    df['SMA50'] = calculate_sma(df['Close'], 50)
    
    # 200 Day Moving Average
    df['SMA200'] = calculate_sma(df['Close'], 200)
    
    # Dynamic Day High and Low
    df[f'{darvas_window}D_High'] = df['High'].rolling(window=darvas_window).max()
    df[f'{darvas_window}D_Low'] = df['Low'].rolling(window=darvas_window).min()
    
    # Dynamic Day Average Volume
    df[f'{darvas_window}D_Avg_Vol'] = df['Volume'].rolling(window=darvas_window).mean()
    
    # Volume Ratio (Today's Volume / Dynamic Day Average Volume)
    df['Vol_Ratio'] = df['Volume'] / df[f'{darvas_window}D_Avg_Vol']
    
    # 52 Week High (Approx 252 trading days)
    df['52W_High'] = df['High'].rolling(window=252).max()
    
    # Distance from 52 Week High (in percentage)
    df['52W_High_Dist'] = ((df['52W_High'] - df['Close']) / df['52W_High']) * 100
    
    return df
