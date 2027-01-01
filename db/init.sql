CREATE TABLE IF NOT EXISTS public.sentiment_history (
    id SERIAL PRIMARY KEY,
    news TEXT NOT NULL,
    ml_sentiment VARCHAR(20),
    finbert_sentiment VARCHAR(20),
    confidence DOUBLE PRECISION,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);