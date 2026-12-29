import streamlit as st
import requests

st.set_page_config(
    page_title="FinSight AI",
    layout="wide"
)

st.title("Fin-Tech AI")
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

st.subheader("Company Detection")

# Detect companies whenever news changes
if news.strip():

    refresh = st.button("Refresh Company Detection")

    if (
        refresh
        or st.session_state.get("company_text") != news
    ):

        st.session_state["detected_companies"] = []
        st.session_state["company_text"] = news
        st.session_state.pop("selected_company", None)

        try:

            response = requests.post(
                "http://127.0.0.1:8000/companies",
                json={"text": news},
                timeout=15
            )

            response.raise_for_status()

            st.session_state["detected_companies"] = (
                response.json()
            )

        except requests.RequestException:
            st.error("Company detection API unavailable")

detected = []

if st.session_state.get("company_text") == news:

    detected = st.session_state.get(
        "detected_companies", []
    )

company_options = {
    item["company"]: item["symbol"]
    for item in detected
}

if not detected:
    st.info("No supported company detected")

company_options["Manual ticker"] = ""

selected_company = st.selectbox(
    "Select Company",
    list(company_options.keys()),
    key="selected_company"
)

if selected_company == "Manual ticker":

    symbol = st.text_input(
        "Enter Stock Symbol"
    ).strip().upper()

else:

    symbol = company_options[selected_company]

    st.success(f"Detected Stock Symbol: {symbol}")

if st.button("Analyze Risk"):

    if not symbol:
        st.warning("Please select or enter a stock symbol")

    else:

        try:

            response = requests.get(
                f"http://127.0.0.1:8000/risk/{symbol}",
                timeout=60
            )

            response.raise_for_status()

            result = response.json()

            if "error" in result:
                st.warning(result["error"])

            else:
                st.json(result)

        except requests.RequestException:
            st.error("Risk analysis API unavailable")

if st.button("Show History"):
    response = requests.get(
        "http://127.0.0.1:8000/history",
        timeout=10
    )

    if response.ok:
        st.dataframe(response.json())
    else:
        st.error(f"Prediction failed: {response.status_code}")
        st.code(response.text)