import sys
import pandas as pd
import yfinance as yf
from sqlalchemy import text
from db import get_engine

TICKERS = ["AAPL", "NVDA", "META", "BTC-USD"]

def fetch_and_store():
    engine = get_engine()
    data = yf.download(TICKERS, period="1d", interval="1m", group_by="ticker", auto_adjust=False)

    rows = []
    for ticker in TICKERS:
        try:
            df = data[ticker].dropna()
        except KeyError:
            print(f"No data for {ticker}, skipping")
            continue

        for ts, row in df.iterrows():
            rows.append({
                "ticker": ticker,
                "ts": ts.to_pydatetime(),
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "volume": int(row["Volume"]),
            })

    if not rows:
        print("No rows fetched.")
        return

    df_all = pd.DataFrame(rows)
    print(f"Fetched {len(df_all)} rows across {df_all['ticker'].nunique()} tickers")

    insert_sql = text("""
        INSERT INTO prices (ticker, ts, open, high, low, close, volume)
        VALUES (:ticker, :ts, :open, :high, :low, :close, :volume)
        ON CONFLICT (ticker, ts) DO NOTHING
    """)

    with engine.begin() as conn:
        conn.execute(insert_sql, df_all.to_dict(orient="records"))

    print("Insert complete.")

if __name__ == "__main__":
    fetch_and_store()