import pandas as pd
import pandas_ta as ta
from sqlalchemy import text
from db import get_engine

TICKERS = ["AAPL", "NVDA", "META", "BTC-USD"]

def compute_and_store():
    engine = get_engine()

    for ticker in TICKERS:
        with engine.connect() as conn:
            result = conn.execute(
                text("""
                    SELECT ts, open, high, low, close, volume
                    FROM prices
                    WHERE ticker = :ticker
                    ORDER BY ts DESC
                    LIMIT 500
                """),
                {"ticker": ticker},
            )
            rows_raw = result.fetchall()
            cols = result.keys()

        df = pd.DataFrame(rows_raw, columns=cols)

        if df.empty or len(df) < 30:
            print(f"{ticker}: not enough data ({len(df)} rows), skipping")
            continue

        df = df.sort_values("ts").reset_index(drop=True)

        df["rsi_14"] = ta.rsi(df["close"], length=14)

        macd = ta.macd(df["close"], fast=12, slow=26, signal=9)
        macd_col = [c for c in macd.columns if c.startswith("MACD_")][0]
        macds_col = [c for c in macd.columns if c.startswith("MACDs_")][0]
        df["macd"] = macd[macd_col]
        df["macd_signal"] = macd[macds_col]

        bb = ta.bbands(df["close"], length=20, std=2)
        bbu_col = [c for c in bb.columns if c.startswith("BBU_")][0]
        bbl_col = [c for c in bb.columns if c.startswith("BBL_")][0]
        df["bb_upper"] = bb[bbu_col]
        df["bb_lower"] = bb[bbl_col]
        df["bb_width"] = df["bb_upper"] - df["bb_lower"]

        df["rolling_vol_20"] = df["close"].pct_change().rolling(20).std()

        df["close_lag_1"] = df["close"].shift(1)
        df["close_lag_5"] = df["close"].shift(5)
        df["volume_lag_1"] = df["volume"].shift(1)

        df = df.dropna(subset=["rsi_14", "macd", "bb_upper", "rolling_vol_20"])

        if df.empty:
            print(f"{ticker}: no rows after dropna, skipping")
            continue

        rows = []
        for _, row in df.iterrows():
            rows.append({
                "ticker": ticker,
                "ts": row["ts"],
                "rsi_14": float(row["rsi_14"]),
                "macd": float(row["macd"]),
                "macd_signal": float(row["macd_signal"]),
                "bb_upper": float(row["bb_upper"]),
                "bb_lower": float(row["bb_lower"]),
                "bb_width": float(row["bb_width"]),
                "rolling_vol_20": float(row["rolling_vol_20"]),
                "close_lag_1": float(row["close_lag_1"]) if pd.notna(row["close_lag_1"]) else None,
                "close_lag_5": float(row["close_lag_5"]) if pd.notna(row["close_lag_5"]) else None,
                "volume_lag_1": float(row["volume_lag_1"]) if pd.notna(row["volume_lag_1"]) else None,
            })

        insert_sql = text("""
            INSERT INTO features (
                ticker, ts, rsi_14, macd, macd_signal,
                bb_upper, bb_lower, bb_width, rolling_vol_20,
                close_lag_1, close_lag_5, volume_lag_1
            ) VALUES (
                :ticker, :ts, :rsi_14, :macd, :macd_signal,
                :bb_upper, :bb_lower, :bb_width, :rolling_vol_20,
                :close_lag_1, :close_lag_5, :volume_lag_1
            )
            ON CONFLICT (ticker, ts) DO UPDATE SET
                rsi_14 = EXCLUDED.rsi_14,
                macd = EXCLUDED.macd,
                macd_signal = EXCLUDED.macd_signal,
                bb_upper = EXCLUDED.bb_upper,
                bb_lower = EXCLUDED.bb_lower,
                bb_width = EXCLUDED.bb_width,
                rolling_vol_20 = EXCLUDED.rolling_vol_20,
                close_lag_1 = EXCLUDED.close_lag_1,
                close_lag_5 = EXCLUDED.close_lag_5,
                volume_lag_1 = EXCLUDED.volume_lag_1
        """)

        with engine.begin() as conn:
            conn.execute(insert_sql, rows)
        print(f"{ticker}: upserted {len(rows)} feature rows")

if __name__ == "__main__":
    compute_and_store()