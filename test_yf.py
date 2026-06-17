import yfinance as yf

for sym in ["RELIANCE.NS", "TCS.NS", "ABC.NS", "ZOMATO.NS"]:
    ticker = yf.Ticker(sym)
    try:
        opts = ticker.options
        print(f"{sym}: has {len(opts)} option dates -> {'YES' if len(opts)>0 else 'NO'}")
    except Exception as e:
        print(f"{sym}: error -> {e}")
