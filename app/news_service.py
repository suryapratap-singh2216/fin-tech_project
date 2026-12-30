import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

FINANCIAL_TERMS = [
    "revenue", "revenues",
    "profit", "profits",
    "loss", "losses",
    "earnings",
    "stock", "stocks",
    "shares",
    "investment", "investments",
    "funding", "fundraising",
    "valuation",
    "IPO",
    "acquisition",
    "dividend",
    "financial results",
    "market cap",
    "stock market",
    "sales"
]

def contains_term(text, term):

    return bool(
        re.search(
            r"\b" + re.escape(term) + r"\b",
            text,
            re.IGNORECASE
        )
    )

def fetch_news(query):

    api_key = os.getenv("NEWS_API_KEY")

    if not api_key:
        raise ValueError("NEWS_API_KEY is missing")

    query = query.strip() or "Nifty OR Sensex"

    topics = []

    for term in re.split(
        r"\s+OR\s+", query, flags=re.IGNORECASE
    ):

        term = term.replace('"', '').strip()

        if term.lower().replace(" ", "") == "openai":
            topics.extend(["OpenAI", "Open AI"])

        elif term:
            topics.append(term)

    if not topics:
        return []

    company_query = " OR ".join(
        f'"{term}"' for term in topics
    )

    financial_query = " OR ".join(
        f'"{term}"' for term in FINANCIAL_TERMS
    )

    final_query = (
        f"({company_query}) AND ({financial_query})"
    )

    response = requests.get(
        "https://newsapi.org/v2/everything",
        headers={"X-Api-Key": api_key},
        params={
            "q": final_query,
            "searchIn": "title,description",
            "language": "en",
            "sortBy": "relevancy",
            "pageSize": 50
        },
        timeout=30
    )

    response.raise_for_status()

    articles = response.json().get("articles", [])

    results = []
    seen = set()

    for article in articles:

        title = article.get("title") or ""
        description = article.get("description") or ""
        url = article.get("url") or ""

        text = title + " " + description

        company_match = any(
            contains_term(text, term)
            for term in topics
        )

        financial_match = any(
            contains_term(text, term)
            for term in FINANCIAL_TERMS
        )

        key = title.strip().casefold()

        if not title or not url or key in seen:
            continue

        if not company_match or not financial_match:
            continue

        seen.add(key)

        results.append({
            "title": title,
            "description": description,
            "source": (
                article.get("source") or {}
            ).get("name"),
            "published_at": article.get("publishedAt"),
            "url": url
        })

        if len(results) == 10:
            break

    return results