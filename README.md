# Real-Time Stock Market Risk Monitor

An end-to-end data engineering and machine learning pipeline that ingests live market data, computes technical indicators, trains a volatility-spike classifier, and visualizes risk in a real-time dashboard — fully orchestrated and self-running.

<img width="1825" height="966" alt="image" src="https://github.com/user-attachments/assets/d7041ca6-d902-4400-a9d2-f9535053ac3b" />

## Overview

This project simulates a production-grade quantitative risk monitoring system. Every 5 minutes, an automated pipeline:

1. Ingests live 1-minute OHLCV data for a portfolio of tickers (AAPL, NVDA, META, BTC-USD)
2. Computes technical indicators (RSI, MACD, Bollinger Bands, rolling volatility, lag features)
3. Trains and scores a LightGBM classifier that predicts the probability of a near-term volatility spike for each ticker
4. Visualizes live prices, risk scores, and portfolio-level alerts in a Streamlit dashboard

## Architecture

yfinance (live OHLCV) feeds into Airflow DAGs running every 5 minutes, which write into a PostgreSQL time-series schema, which powers a Streamlit dashboard.

The three DAGs run in sequence on the same schedule:

- fetch_prices (ingestion)
- compute_features (RSI / MACD / Bollinger Bands / Volatility)
- train_score_risk (LightGBM classifier)

## Tech Stack

- Orchestration: Apache Airflow 2.9
- Database: PostgreSQL 15
- Data ingestion: yfinance
- Feature engineering: pandas, pandas-ta
- Machine learning: LightGBM, scikit-learn
- Dashboard: Streamlit, Plotly
- Containerization: Docker, Docker Compose

## Database Schema

- prices: Raw OHLCV data per ticker per minute
- features: Computed technical indicators
- risk_scores: Model-predicted volatility-spike probabilities
- anomalies: Flagged unusual price movements (Z-score based)
- alerts: Portfolio-level alert log

A latest_risk view exposes the most recent risk score per ticker for fast dashboard queries.

## Machine Learning Approach

The risk model is a LightGBM binary classifier trained on engineered technical features (RSI, MACD, Bollinger Band width, rolling volatility, lagged prices/volume). The target label is defined dynamically: a "spike" is when a ticker's rolling 20-period volatility, 15 minutes into the future, exceeds the 75th percentile of its own historical distribution — making the threshold self-calibrating per ticker rather than a fixed global cutoff.

The model retrains on every pipeline run using the full available history, which at this data scale (minute-level granularity) takes well under a second and keeps the model continuously adapted to the current market regime.

## Getting Started

### Prerequisites

- Docker Desktop
- Python 3.10+ (for running the Streamlit dashboard locally)

### Setup

Step 1: Clone the repository

  git clone https://github.com/red1iscoding/realtime-stock-risk-monitor.git
  cd realtime-stock-risk-monitor

Step 2: Copy the environment template and configure secrets

  cp .env.example .env

Generate a Fernet key for Airflow:

  pip install cryptography
  python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

Paste the result into AIRFLOW__CORE__FERNET_KEY in .env.

Step 3: Build and start all services

  docker compose build
  docker compose up -d

Step 4: Access Airflow at http://localhost:8080 (default credentials in .env.example), and unpause the three DAGs:

- fetch_stock_prices
- compute_stock_features
- train_score_risk

Step 5: Run the dashboard

  pip install -r dashboard/requirements.txt
  streamlit run dashboard/app.py

Open http://localhost:8501

## Pipeline Details

### fetch_stock_prices (every 5 min)
Pulls 1-minute OHLCV bars via yfinance and upserts into prices with conflict-safe deduplication on (ticker, ts).

### compute_stock_features (every 5 min)
Computes RSI(14), MACD(12,26,9), Bollinger Bands(20,2), rolling volatility, and lag features over a 500-bar rolling window, upserting results into features.

### train_score_risk (every 5 min)
Trains a LightGBM classifier on the full feature history per ticker and scores the latest data point, writing the resulting risk probability to risk_scores.

## Project Structure

- dags/ — Airflow DAG definitions (fetch_prices_dag.py, compute_features_dag.py, train_score_dag.py)
- scripts/ — Core pipeline logic: db.py, fetch_prices.py, compute_features.py, train_and_score.py, init_db.sql
- dashboard/ — Streamlit application (app.py)
- docker-compose.yml
- Dockerfile
- requirements.txt
- .env.example

## Future Improvements

- Z-score based anomaly detection populating the anomalies table
- FinBERT-based news sentiment as a secondary risk signal
- Slack/email alerting on high-risk predictions
- Backtesting view for historical model performance
- Containerized dashboard service

## License

MIT
