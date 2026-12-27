import streamlit as st
import requests

st.set_page_config(
    page_title="FinSight AI",
    layout="wide"
)

st.title("FinSight AI")
st.subheader("Financial News Intelligence")

news = st.text_area("Enter financial news")

if st.button("Analyze Sentiment") and news.strip():

    response = requests.post(
        "http://127.0.0.1:8000/predict",
        json={"text": news},
        timeout=120
    )

    if response.ok:
        result = response.json()

        col1, col2, col3 = st.columns(3)

        col1.metric("ML Sentiment", result["ml_sentiment"])
        col2.metric("FinBERT Sentiment", result["finbert_sentiment"])
        col3.metric("Confidence", f"{result['confidence']:.2%}")
    else:
        st.error("Prediction failed.")

symbol = st.text_input("Stock Symbol", "AAPL")

if st.button("Analyze Risk"):

    response = requests.get(
        f"http://127.0.0.1:8000/risk/{symbol}",
        timeout=60
    )

    if response.ok:
        st.json(response.json())
    else:
        st.error("Market data unavailable.")

st.caption("Educational analysis, not a trading recommendation.")