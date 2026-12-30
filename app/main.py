from fastapi import FastAPI
from pydantic import BaseModel
from transformers import pipeline
from app.company_detector import detect_companies
from app.database import save_prediction, get_history
from pathlib import Path
import requests
from fastapi import HTTPException
from app.news_service import fetch_news
from app.explainability import explain_prediction
import joblib
from datetime import date
from app.market_impact import calculate_impact
import yfinance as yf
import numpy as np

app = FastAPI(title='fin-tech AI')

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
    return {"message": "Fin-tech AI is running"}


@app.post("/predict")
def predict(news: News):

    ml_prediction = ml_model.predict([news.text])[0]

    transformer_result = finbert(
        news.text, truncation=True
    )[0]

    save_prediction(
        news.text,
        str(ml_prediction),
        transformer_result["label"],
        float(transformer_result["score"])
    )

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

@app.get("/history")
def history():
    return get_history()

@app.post("/companies")
def companies(news: News):

    result = detect_companies(news.text)

    return result

@app.get("/news")
def latest_news(q: str = "Nifty OR Sensex"):

    try:
        return fetch_news(q)

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="News provider request failed"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )

@app.post("/explain")
def explain(news: News):

    if not news.text.strip():

        raise HTTPException(
            status_code=400,
            detail="News cannot be empty"
        )

    try:

        return explain_prediction(
            news.text,
            finbert
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
@app.get("/impact")
def market_impact(symbol: str, event_date: date):

    try:

        return calculate_impact(
            symbol.strip().upper(),
            event_date
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except RuntimeError as e:

        raise HTTPException(
            status_code=502,
            detail=str(e)
        )