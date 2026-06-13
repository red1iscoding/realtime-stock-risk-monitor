import numpy as np
import pandas as pd
import lightgbm as lgb
from sqlalchemy import text
from db import get_engine

TICKERS = ["AAPL", "NVDA", "META", "BTC-USD"]

FEATURE_COLS = [
    "rsi_14", "macd", "macd_signal",
    "bb_width", "rolling_vol_20",
    "close_lag_1", "close_lag_5", "volume_lag_1",
]

MIN_ROWS_TO_TRAIN = 60
FUTURE_HORIZON = 3
SPIKE_QUANTILE = 0.75


def load_features(engine, ticker):
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT ts, rsi_14, macd, macd_signal, bb_width,
                       rolling_vol_20, close_lag_1, close_lag_5, volume_lag_1
                FROM features
                WHERE ticker = :ticker
                ORDER BY ts ASC
            """),
            {"ticker": ticker},
        )
        rows = result.fetchall()
        cols = result.keys()
    return pd.DataFrame(rows, columns=cols)


def build_training_set(df):
    df = df.copy()
    df["future_vol"] = df["rolling_vol_20"].shift(-FUTURE_HORIZON)
    df = df.dropna(subset=FEATURE_COLS + ["future_vol"])

    if len(df) < MIN_ROWS_TO_TRAIN:
        return None, None, None

    threshold = df["future_vol"].quantile(SPIKE_QUANTILE)
    df["is_spike"] = (df["future_vol"] > threshold).astype(int)

    if df["is_spike"].nunique() < 2:
        return None, None, None

    X = df[FEATURE_COLS]
    y = df["is_spike"]
    return X, y, threshold


def train_and_score():
    engine = get_engine()

    for ticker in TICKERS:
        df = load_features(engine, ticker)

        if df.empty or len(df) < MIN_ROWS_TO_TRAIN:
            print(f"{ticker}: not enough feature rows ({len(df)}), skipping")
            continue

        X, y, threshold = build_training_set(df)
        if X is None:
            print(f"{ticker}: insufficient class variety for training, skipping")
            continue

        model = lgb.LGBMClassifier(
            n_estimators=100,
            learning_rate=0.05,
            max_depth=4,
            min_child_samples=5,
            verbose=-1,
        )
        model.fit(X, y)

        latest = df.iloc[[-1]]
        latest_X = latest[FEATURE_COLS]
        score = float(model.predict_proba(latest_X)[0][1])
        is_spike = bool(score >= 0.5)
        latest_ts = pd.Timestamp(latest["ts"].values[0]).to_pydatetime()

        with engine.begin() as conn:
            conn.execute(
                text("""
                    INSERT INTO risk_scores (ticker, ts, score, is_spike, model_ver)
                    VALUES (:ticker, :ts, :score, :is_spike, :model_ver)
                    ON CONFLICT (ticker, ts) DO UPDATE SET
                        score = EXCLUDED.score,
                        is_spike = EXCLUDED.is_spike,
                        model_ver = EXCLUDED.model_ver
                """),
                {
                    "ticker": ticker,
                    "ts": latest_ts,
                    "score": score,
                    "is_spike": is_spike,
                    "model_ver": "lgbm_v1",
                },
            )

        print(f"{ticker}: trained on {len(X)} rows | latest risk score = {score:.3f} | spike={is_spike}")


if __name__ == "__main__":
    train_and_score()