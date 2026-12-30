from datetime import timedelta

import pandas as pd
import yfinance as yf


def calculate_impact(symbol, event_date):

    start_date = event_date - timedelta(days=15)

    end_date = event_date + timedelta(days=15)

    ticker = yf.Ticker(symbol)

    try:

        data = ticker.history(
            start=start_date.isoformat(),
            end=end_date.isoformat(),
            interval="1d",
            auto_adjust=True
        )

    except Exception as exc:

        raise RuntimeError(
            "Unable to fetch market data"
        ) from exc

    if data.empty:

        raise ValueError("No market data found")

    data = data.dropna(subset=["Close"])

    # Exclude today's potentially incomplete trading candle

    today = pd.Timestamp.now(
        tz=data.index.tz
    ).date()

    data = data[data.index.date < today]

    # Price before news publication date

    before = data[
        data.index.date < event_date
    ]

    # Price after news publication date

    after = data[
        data.index.date > event_date
    ]

    if before.empty or after.empty:

        raise ValueError(
            "Insufficient completed trading data "
            "before or after the news date"
        )

    before_price = float(
        before["Close"].iloc[-1]
    )

    after_price = float(
        after["Close"].iloc[0]
    )

    if before_price <= 0:

        raise ValueError("Invalid historical price")

    price_change = (
        (after_price - before_price)
        / before_price
    ) * 100

    return {
        "symbol": symbol,
        "event_date": event_date.isoformat(),

        "before_date": (
            before.index[-1].date().isoformat()
        ),

        "after_date": (
            after.index[0].date().isoformat()
        ),

        "price_before": round(before_price, 2),

        "price_after": round(after_price, 2),

        "price_change_percent": round(price_change, 2)
    }