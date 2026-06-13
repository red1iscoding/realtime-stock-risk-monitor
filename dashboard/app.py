import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from sqlalchemy import create_engine, text
import time

st.set_page_config(page_title="Stock Risk Monitor", layout="wide")

DB_URL = "postgresql+psycopg2://stockuser:stockpass@localhost:5432/stockdb"

@st.cache_resource
def get_engine():
    return create_engine(DB_URL)

engine = get_engine()

TICKERS = ["AAPL", "NVDA", "META", "BTC-USD"]

st.title("Real-Time Stock Market Risk Monitor")

with engine.connect() as conn:
    result = conn.execute(text("SELECT * FROM latest_risk"))
    risk_df = pd.DataFrame(result.fetchall(), columns=result.keys())

high_risk = risk_df[risk_df["score"] >= 0.75]
if not high_risk.empty:
    tickers_str = ", ".join(high_risk["ticker"].tolist())
    st.error("High volatility risk detected: " + tickers_str)
else:
    st.success("No high-risk tickers detected")

st.divider()

st.subheader("Live Risk Scores")
cols = st.columns(len(TICKERS))

for i, ticker in enumerate(TICKERS):
    row = risk_df[risk_df["ticker"] == ticker]
    with cols[i]:
        if row.empty:
            st.metric(ticker, "No data")
        else:
            score = row["score"].values[0]
            is_spike = row["is_spike"].values[0]
            if score >= 0.75:
                label = "[HIGH] " + ticker
            elif score >= 0.4:
                label = "[MED] " + ticker
            else:
                label = "[LOW] " + ticker
            st.metric(label, f"{score:.1%}", "SPIKE" if is_spike else "Normal")

st.divider()

st.subheader("Live Prices (last 2 hours)")

for ticker in TICKERS:
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT ts, close FROM prices
                WHERE ticker = :ticker
                ORDER BY ts DESC
                LIMIT 120
            """),
            {"ticker": ticker},
        )
        df = pd.DataFrame(result.fetchall(), columns=result.keys())

    if df.empty:
        st.write(ticker + ": no data yet")
        continue

    df = df.sort_values("ts")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["ts"], y=df["close"], mode="lines", name=ticker))
    fig.update_layout(title=ticker, height=250, margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Recent Anomalies")
with engine.connect() as conn:
    result = conn.execute(text("SELECT ticker, ts, close, z_score, flagged FROM anomalies ORDER BY ts DESC LIMIT 20"))
    anomalies_df = pd.DataFrame(result.fetchall(), columns=result.keys())

if anomalies_df.empty:
    st.write("No anomalies recorded yet.")
else:
    st.dataframe(anomalies_df, use_container_width=True)

st.caption("Last refreshed: " + str(pd.Timestamp.now()))

time.sleep(60)
st.rerun()
