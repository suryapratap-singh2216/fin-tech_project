import os
from urllib.parse import quote

import pandas as pd
import requests
import streamlit as st


# ==================== PAGE CONFIGURATION ====================

st.set_page_config(
    page_title="Fin-Tech AI",
    page_icon="📈",
    layout="wide"
)

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


PAGES = [
    "News Search",
    "Sentiment Analysis",
    "Stock Risk",
    "Analysis History"
]


# ==================== SESSION STATE ====================

defaults = {
    "page": "News Search",
    "articles": [],
    "search_query": "Nifty OR Sensex",
    "news_searched": False,
    "analysis_text": "",
    "analysis_source": None,
    "prediction": None,
    "companies": None,
    "risk_symbol": "",
    "risk_result": None,
    "history": None,
    "explanation": None,
    "impact_result": None
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ==================== API CONNECTION ====================

def call_api(method, endpoint, timeout=30, **kwargs):

    try:

        response = requests.request(
            method,
            API_URL + endpoint,
            timeout=timeout,
            **kwargs
        )

        data = response.json()

        if not response.ok:

            if isinstance(data, dict):
                detail = data.get("detail", "Request failed")
            else:
                detail = "Request failed"

            st.error(
                f"API Error {response.status_code}: {detail}"
            )

            return None

        if isinstance(data, dict) and data.get("error"):

            st.warning(data["error"])
            return None

        return data

    except requests.exceptions.ConnectionError:

        st.error(
            "Backend connection failed. "
            "Start FastAPI on port 8000."
        )

    except requests.exceptions.Timeout:

        st.error("Request timed out. Please try again.")

    except requests.exceptions.RequestException as e:

        st.error(f"API request failed: {e}")

    except ValueError:

        st.error("Backend returned an invalid response.")

    return None


# ==================== BACKEND STATUS ====================

@st.cache_data(ttl=20, show_spinner=False)
def get_endpoints():

    try:

        response = requests.get(
            API_URL + "/openapi.json",
            timeout=3
        )

        response.raise_for_status()

        return list(
            response.json().get("paths", {}).keys()
        )

    except (requests.RequestException, ValueError):

        return None


# ==================== HELPER FUNCTIONS ====================

def format_confidence(value):

    try:

        score = float(value)

        if 0 <= score <= 1:
            return f"{score:.2%}"

    except (ValueError, TypeError):
        pass

    return "Unavailable"


def format_number(value, suffix=""):

    try:

        number = float(value)

        if pd.notna(number) and abs(number) != float("inf"):
            return f"{number:,.2f}{suffix}"

    except (ValueError, TypeError):
        pass

    return "Unavailable"


def format_date(value):

    if not value:
        return "Unknown date"

    try:

        date = pd.to_datetime(value, utc=True)

        if pd.isna(date):
            return "Unknown date"

        return date.tz_convert(
            "Asia/Kolkata"
        ).strftime("%d %b %Y, %I:%M %p IST")

    except (ValueError, TypeError, OverflowError):

        return str(value)


def reset_analysis():

    st.session_state["prediction"] = None
    st.session_state["companies"] = None
    st.session_state["explanation"] = None

    st.session_state.pop("company_choice", None)


def use_article(article):

    title = article.get("title") or ""
    description = article.get("description") or ""

    text = ". ".join(
        part.strip().rstrip(".")
        for part in [title, description]
        if part.strip()
    )

    st.session_state["analysis_text"] = text
    st.session_state["news_editor"] = text
    st.session_state["analysis_source"] = article

    reset_analysis()

    st.session_state["page"] = "Sentiment Analysis"


def update_news():

    text = st.session_state["news_editor"].strip()

    if text != st.session_state["analysis_text"]:

        st.session_state["analysis_text"] = text
        st.session_state["analysis_source"] = None

        reset_analysis()


def clear_news():

    st.session_state["analysis_text"] = ""
    st.session_state["news_editor"] = ""
    st.session_state["analysis_source"] = None

    reset_analysis()


def open_risk_page(symbol):

    st.session_state["risk_symbol"] = symbol
    st.session_state["risk_ticker"] = symbol
    st.session_state["risk_result"] = None
    st.session_state["impact_result"] = None

    st.session_state.pop("impact_date", None)

    st.session_state["page"] = "Stock Risk"


def update_ticker():

    symbol = st.session_state[
        "risk_ticker"
    ].strip().upper()

    if symbol != st.session_state["risk_symbol"]:

        st.session_state["risk_symbol"] = symbol
        st.session_state["risk_result"] = None
        st.session_state["impact_result"] = None


def show_source(article):

    source = article.get("source") or "Unknown publisher"

    st.caption(
        f"{source} | "
        f"{format_date(article.get('published_at'))}"
    )

    url = article.get("url")

    if isinstance(url, str) and url.startswith(
        ("https://", "http://")
    ):

        st.link_button(
            "Read Original News",
            url
        )


# ==================== SIDEBAR ====================

with st.sidebar:

    st.title("📈 Fin-Tech AI")

    st.caption(
        "Financial News Intelligence Platform"
    )

    page = st.radio(
        "Navigation",
        PAGES,
        key="page"
    )

    st.divider()

    if st.button("Check Backend Connection"):

        get_endpoints.clear()

    endpoints = get_endpoints()

    if endpoints is None:

        st.warning("Backend Not Verified")

    else:

        st.success("Backend Connected")

    st.caption(API_URL)

    st.divider()

    st.caption(
        "Educational analysis, "
        "not a trading recommendation."
    )


# ==================== PAGE 1: NEWS SEARCH ====================

if page == "News Search":

    st.title("Latest Financial News")

    with st.form("news_search_form"):

        query = st.text_input(
            "Search Company or Financial Topic",
            value=st.session_state["search_query"],
            placeholder="Reliance, TCS, OpenAI...",
            max_chars=120
        )

        fetch_button = st.form_submit_button(
            "Fetch News",
            type="primary"
        )

    if fetch_button:

        st.session_state["articles"] = []
        st.session_state["news_searched"] = False
        st.session_state["search_query"] = query.strip()

        st.session_state.pop("article_choice", None)

        if not query.strip():

            st.warning("Enter a company or financial topic.")

        else:

            with st.spinner("Fetching financial news..."):

                articles = call_api(
                    "GET",
                    "/news",
                    params={"q": query.strip()},
                    timeout=45
                )

            if isinstance(articles, list):

                st.session_state["articles"] = [
                    article for article in articles
                    if isinstance(article, dict)
                    and article.get("title")
                ]

                st.session_state["news_searched"] = True

            elif articles is not None:

                st.error("Unexpected news API response.")


    articles = st.session_state["articles"]

    if not articles:

        if st.session_state["news_searched"]:

            st.info(
                "No matching financial news found. "
                "Try a different company."
            )

    else:

        st.caption(
            f"{len(articles)} articles found"
        )

        selected = st.selectbox(
            "Select News Article",
            range(len(articles)),
            format_func=lambda i: articles[i]["title"],
            key="article_choice"
        )

        article = articles[selected]

        with st.container(border=True):

            st.subheader(article["title"])

            st.write(
                article.get("description")
                or "Description unavailable"
            )

            show_source(article)

            st.button(
                "Analyze This Article",
                type="primary",
                on_click=use_article,
                args=(article,)
            )


# ==================== PAGE 2: SENTIMENT ANALYSIS ====================

elif page == "Sentiment Analysis":

    st.title("Financial Sentiment Analysis")

    source = st.session_state["analysis_source"]

    if source:

        show_source(source)

    if "news_editor" not in st.session_state:

        st.session_state["news_editor"] = (
            st.session_state["analysis_text"]
        )

    news = st.text_area(
        "Enter Financial News",
        height=170,
        key="news_editor",
        on_change=update_news,
        placeholder="Enter financial news or select a fetched article..."
    ).strip()

    st.caption(
        "Enter financial news for reliable domain-specific analysis."
    )

    col1, col2, col3 = st.columns([2, 2, 1])

    analyze_button = col1.button(
        "Analyze Sentiment",
        type="primary",
        disabled=not news
    )

    detect_button = col2.button(
        "Detect Companies",
        disabled=not news
    )

    col3.button(
        "Clear",
        on_click=clear_news
    )

    # Sentiment prediction

    if analyze_button:

        reset_analysis()

        st.session_state["analysis_text"] = news

        with st.spinner("Analyzing financial sentiment..."):

            result = call_api(
                "POST",
                "/predict",
                json={"text": news},
                timeout=120
            )

            if isinstance(result, dict):

                st.session_state["prediction"] = result
                st.session_state["history"] = None

            companies = call_api(
                "POST",
                "/companies",
                json={"text": news},
                timeout=15
            )

            if isinstance(companies, list):

                st.session_state["companies"] = companies

    # Separate company detection

    elif detect_button:

        st.session_state["companies"] = None

        st.session_state.pop("company_choice", None)

        companies = call_api(
            "POST",
            "/companies",
            json={"text": news}
        )

        if isinstance(companies, list):

            st.session_state["companies"] = companies


    # Show sentiment results

    result = st.session_state["prediction"]

    if result:

        st.divider()

        st.subheader("Sentiment Results")

        ml = str(
            result.get("ml_sentiment") or "Unavailable"
        ).lower()

        finbert = str(
            result.get("finbert_sentiment") or "Unavailable"
        ).lower()

        confidence = result.get("confidence")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "ML Sentiment",
            ml.title()
        )

        c2.metric(
            "FinBERT Sentiment",
            finbert.title()
        )

        c3.metric(
            "FinBERT Confidence",
            format_confidence(confidence)
        )

        if ml != "unavailable" and finbert != "unavailable":

            if ml == finbert:

                st.success(
                    "Both models agree on the sentiment."
                )

            else:

                st.warning(
                    "Models disagree. Manual review recommended."
                )


        # Optional Explainable AI feature

        if endpoints and "/explain" in endpoints:

            with st.expander("Explainable AI — LIME"):

                if st.button("Explain Prediction"):

                    st.session_state["explanation"] = None

                    with st.spinner(
                        "Generating model explanation..."
                    ):

                        explanation = call_api(
                            "POST",
                            "/explain",
                            json={"text": news},
                            timeout=300
                        )

                        if isinstance(explanation, dict):

                            st.session_state[
                                "explanation"
                            ] = explanation

                explanation = st.session_state["explanation"]

                if explanation:

                    st.write(
                        "Explained Class:",
                        explanation.get("explained_label")
                    )

                    df = pd.DataFrame(
                        explanation.get("important_words") or []
                    )

                    if {"word", "weight"}.issubset(df.columns):

                        df["weight"] = pd.to_numeric(
                            df["weight"],
                            errors="coerce"
                        )

                        df = df.dropna(subset=["weight"])

                        if not df.empty:

                            st.bar_chart(
                                df.set_index("word")["weight"]
                            )

                            st.dataframe(
                                df,
                                hide_index=True
                            )

                            st.caption(
                                "Positive weights support the explained "
                                "class. Negative weights oppose it."
                            )


    # Company detection results

    detected = st.session_state["companies"]

    if detected is not None:

        st.divider()

        st.subheader("Detected Companies")

        if not detected:

            st.info(
                "No supported company detected. "
                "You can enter a ticker manually in Stock Risk."
            )

        else:

            selected = st.selectbox(
                "Select Company",
                range(len(detected)),
                format_func=lambda i: detected[i]["company"],
                key="company_choice"
            )

            company = detected[selected]

            symbol = company.get("symbol") or ""

            if symbol:

                st.success(
                    f"Stock Symbol: {symbol}"
                )

                st.button(
                    "View Stock Risk",
                    on_click=open_risk_page,
                    args=(symbol,)
                )

            else:

                st.info(
                    "Company detected, but no public stock "
                    "ticker is available in the current mapping."
                )

                st.button(
                    "Enter a Different Ticker",
                    on_click=open_risk_page,
                    args=("",)
                )


# ==================== PAGE 3: STOCK RISK ====================

elif page == "Stock Risk":

    st.title("Stock Risk Analysis")

    if "risk_ticker" not in st.session_state:

        st.session_state["risk_ticker"] = (
            st.session_state["risk_symbol"]
        )

    symbol = st.text_input(
        "Stock Symbol",
        key="risk_ticker",
        placeholder="RELIANCE.NS, TCS.NS, AAPL",
        on_change=update_ticker
    ).strip().upper()

    if st.button(
        "Analyze Risk",
        type="primary",
        disabled=not symbol
    ):

        st.session_state["risk_result"] = None
        st.session_state["risk_symbol"] = symbol

        with st.spinner("Fetching historical market data..."):

            result = call_api(
                "GET",
                f"/risk/{quote(symbol, safe='')}",
                timeout=60
            )

            if isinstance(result, dict):

                st.session_state["risk_result"] = result


    result = st.session_state["risk_result"]

    if result:

        st.divider()

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Stock Symbol",
            result.get("symbol") or symbol
        )

        currency = result.get("currency") or ""

        c2.metric(
            "Latest Returned Price",
            format_number(
                result.get("latest_price"),
                f" {currency}" if currency else ""
            )
        )

        c3.metric(
            "Historical Volatility",
            format_number(
                result.get("historical_volatility_percent"),
                "%"
            )
        )

        st.caption(
            "Historical volatility measures past price "
            "variability. It does not predict future losses."
        )


    # Optional Historical News Impact feature

    if endpoints and "/impact" in endpoints:

        st.divider()

        st.subheader("Historical News Impact")

        today = pd.Timestamp.now(
            tz="Asia/Kolkata"
        ).date()

        event_date = st.date_input(
            "News Publication Date",
            max_value=today,
            key="impact_date"
        )

        impact = st.session_state["impact_result"]

        if impact and (
            impact.get("event_date") != event_date.isoformat()
            or impact.get("symbol") != symbol
        ):

            st.session_state["impact_result"] = None

        if st.button(
            "Analyze Market Impact",
            disabled=not symbol
        ):

            st.session_state["impact_result"] = None

            with st.spinner("Analyzing historical price change..."):

                result = call_api(
                    "GET",
                    "/impact",
                    params={
                        "symbol": symbol,
                        "event_date": event_date.isoformat()
                    },
                    timeout=60
                )

                if isinstance(result, dict):

                    st.session_state["impact_result"] = result


        impact = st.session_state["impact_result"]

        if impact:

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Price Before",
                format_number(impact.get("price_before"))
            )

            c2.metric(
                "Price After",
                format_number(impact.get("price_after"))
            )

            c3.metric(
                "Observed Price Change",
                format_number(
                    impact.get("price_change_percent"),
                    "%"
                )
            )

            st.caption(
                "Historical price changes do not prove "
                "that the selected news caused them."
            )


# ==================== PAGE 4: ANALYSIS HISTORY ====================

elif page == "Analysis History":

    st.title("Previous Analysis History")

    refresh = st.button("Refresh History")

    if refresh or st.session_state["history"] is None:

        with st.spinner("Loading PostgreSQL history..."):

            history = call_api(
                "GET",
                "/history"
            )

            if isinstance(history, list):

                st.session_state["history"] = history


    history = st.session_state["history"]

    if history is None:

        st.info("History is not currently available.")

    elif not history:

        st.info("No saved predictions found.")

    else:

        df = pd.DataFrame(history)

        # Search and Filter

        col1, col2 = st.columns([2, 1])

        search = col1.text_input(
            "Search History",
            placeholder="Search company or news..."
        )

        sentiment_filter = col2.selectbox(
            "Filter FinBERT Sentiment",
            ["All", "Positive", "Negative", "Neutral"]
        )

        filtered_df = df.copy()

        if search.strip() and "news" in filtered_df.columns:

            filtered_df = filtered_df[
                filtered_df["news"].astype(str).str.contains(
                    search.strip(),
                    case=False,
                    regex=False,
                    na=False
                )
            ]

        if (
            sentiment_filter != "All"
            and "finbert_sentiment" in filtered_df.columns
        ):

            filtered_df = filtered_df[
                filtered_df["finbert_sentiment"]
                .astype(str)
                .str.lower()
                == sentiment_filter.lower()
            ]


        # History metrics

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Loaded Records",
            len(df)
        )

        if "finbert_sentiment" in df.columns:

            counts = (
                df["finbert_sentiment"]
                .astype(str)
                .str.lower()
                .value_counts()
            )

            c2.metric(
                "Positive",
                int(counts.get("positive", 0))
            )

            c3.metric(
                "Negative",
                int(counts.get("negative", 0))
            )

            c4.metric(
                "Neutral",
                int(counts.get("neutral", 0))
            )

        st.divider()

        st.caption(
            f"Showing {len(filtered_df)} of {len(df)} "
            "records returned by API"
        )

        if filtered_df.empty:

            st.info("No matching history records.")

        else:

            display_df = filtered_df.copy()

            if "confidence" in display_df.columns:

                display_df["confidence"] = (
                    display_df["confidence"]
                    .apply(format_confidence)
                )

            if "created_at" in display_df.columns:

                display_df["created_at"] = (
                    display_df["created_at"]
                    .apply(format_date)
                )

            display_df = display_df.rename(
                columns={
                    "id": "ID",
                    "news": "Financial News",
                    "ml_sentiment": "ML Sentiment",
                    "finbert_sentiment": "FinBERT Sentiment",
                    "confidence": "FinBERT Confidence",
                    "created_at": "Analyzed At"
                }
            )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                label="Download History CSV",
                data=filtered_df.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="fintech_history.csv",
                mime="text/csv"
            )