import yfinance as yf
from indicators import add_indicators
from darvas import apply_darvas_logic

df = yf.download("RELIANCE.NS", period="220d", progress=False)
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)
    
df = add_indicators(df, 20)
if df is None:
    print("add_indicators returned None")
else:
    res = apply_darvas_logic(df, 20)
    print("Darvas Result:", res)
