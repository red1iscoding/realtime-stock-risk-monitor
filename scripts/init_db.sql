-- Time-series schema for stock risk monitor

CREATE TABLE IF NOT EXISTS prices (
    ticker      TEXT        NOT NULL,
    ts          TIMESTAMPTZ NOT NULL,
    open        DOUBLE PRECISION,
    high        DOUBLE PRECISION,
    low         DOUBLE PRECISION,
    close       DOUBLE PRECISION,
    volume      BIGINT,
    PRIMARY KEY (ticker, ts)
);

CREATE TABLE IF NOT EXISTS features (
    ticker          TEXT        NOT NULL,
    ts              TIMESTAMPTZ NOT NULL,
    rsi_14          DOUBLE PRECISION,
    macd            DOUBLE PRECISION,
    macd_signal     DOUBLE PRECISION,
    bb_upper        DOUBLE PRECISION,
    bb_lower        DOUBLE PRECISION,
    bb_width        DOUBLE PRECISION,
    rolling_vol_20  DOUBLE PRECISION,
    close_lag_1     DOUBLE PRECISION,
    close_lag_5     DOUBLE PRECISION,
    volume_lag_1    DOUBLE PRECISION,
    PRIMARY KEY (ticker, ts)
);

CREATE TABLE IF NOT EXISTS risk_scores (
    ticker      TEXT        NOT NULL,
    ts          TIMESTAMPTZ NOT NULL,
    score       DOUBLE PRECISION,
    is_spike    BOOLEAN     DEFAULT FALSE,
    model_ver   TEXT,
    PRIMARY KEY (ticker, ts)
);

CREATE TABLE IF NOT EXISTS anomalies (
    id          SERIAL PRIMARY KEY,
    ticker      TEXT        NOT NULL,
    ts          TIMESTAMPTZ NOT NULL,
    close       DOUBLE PRECISION,
    z_score     DOUBLE PRECISION,
    flagged     BOOLEAN     DEFAULT TRUE,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS alerts (
    id          SERIAL PRIMARY KEY,
    ticker      TEXT        NOT NULL,
    ts          TIMESTAMPTZ NOT NULL,
    alert_type  TEXT,
    message     TEXT,
    severity    TEXT        CHECK (severity IN ('low','medium','high')),
    acknowledged BOOLEAN    DEFAULT FALSE,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for fast time-range queries
CREATE INDEX IF NOT EXISTS idx_prices_ticker_ts    ON prices (ticker, ts DESC);
CREATE INDEX IF NOT EXISTS idx_features_ticker_ts  ON features (ticker, ts DESC);
CREATE INDEX IF NOT EXISTS idx_risk_ticker_ts      ON risk_scores (ticker, ts DESC);
CREATE INDEX IF NOT EXISTS idx_anomalies_ticker_ts ON anomalies (ticker, ts DESC);

-- Useful view: latest risk score per ticker
CREATE OR REPLACE VIEW latest_risk AS
SELECT DISTINCT ON (ticker)
    ticker, ts, score, is_spike
FROM risk_scores
ORDER BY ticker, ts DESC;