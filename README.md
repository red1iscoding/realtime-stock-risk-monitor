\# 📊 Real-Time Stock Market Risk Monitor



An end-to-end data engineering and machine learning pipeline that ingests live market data, computes technical indicators, trains a volatility-spike classifier, and visualizes risk in a real-time dashboard — fully orchestrated and self-running.



!\[Dashboard Screenshot](docs/dashboard.png)



\## Overview



This project simulates a production-grade quantitative risk monitoring system. Every 5 minutes, an automated pipeline:



1\. \*\*Ingests\*\* live 1-minute OHLCV data for a portfolio of tickers (AAPL, NVDA, META, BTC-USD)

2\. \*\*Computes\*\* technical indicators (RSI, MACD, Bollinger Bands, rolling volatility, lag features)

3\. \*\*Trains and scores\*\* a LightGBM classifier that predicts the probability of a near-term volatility spike for each ticker

4\. \*\*Visualizes\*\* live prices, risk scores, and portfolio-level alerts in a Streamlit dashboard



\## Architecture

┌─────────────┐     ┌──────────────┐     ┌────────────────┐     ┌─────────────┐



│   yfinance   │ --> │   Airflow     │ --> │  PostgreSQL    │ --> │  Streamlit   │



│ (live OHLCV) │     │ DAGs (every   │     │  (time-series  │     │  Dashboard   │



│              │     │  5 minutes)   │     │   schema)      │     │              │



└─────────────┘     └──────────────┘     └────────────────┘     └─────────────┘



│



┌───────────┼────────────┐



│           │            │



fetch\_prices  compute\_features  train\_score\_risk



(ingestion)   (RSI/MACD/BB/Vol) (LightGBM classifier)

