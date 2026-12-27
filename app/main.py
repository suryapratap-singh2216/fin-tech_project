from fastapi import FastAPI
from pydantic import BaseModel
from transformers import pipeline
from pathlib import Path
import joblib
import yfinance as yf
import numpy as np

app = FastAPI(title="FinSight AI")

root = Path(__file__).resolve().parents[1]

ml_model = joblib.load(
    root / "models/sentiment_pipeline.pkl"
)

finbert = pipeline(
    "text-classification",
    model="ProsusAI/finbert",
    device=-1
)


class News(BaseModel):
    text: str


@app.get("/")
def home():
    return {"message": "FinSight AI is running"}


@app.post("/predict")
def predict(news: News):

    ml_prediction = ml_model.predict([news.text])[0]

    transformer_result = finbert(
        news.text, truncation=True
    )[0]

    return {
        "ml_sentiment": str(ml_prediction),
        "finbert_sentiment": transformer_result["label"],
        "confidence": transformer_result["score"]
    }


@app.get("/risk/{symbol}")
def risk(symbol: str):

    data = yf.Ticker(symbol).history(period="3mo")

    if len(data) < 21:
        return {"error": "Insufficient market data"}

    volatility = (
        data["Close"].pct_change().tail(20).std()
        * np.sqrt(252)
    )

    return {
        "symbol": symbol,
        "latest_price": float(data["Close"].iloc[-1]),
        "historical_volatility_percent": float(volatility * 100)
    }