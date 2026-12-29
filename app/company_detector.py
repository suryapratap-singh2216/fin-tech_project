import re

COMPANIES = {
    "Reliance Industries": {
        "symbol": "RELIANCE.NS",
        "aliases": ["reliance industries", "reliance"]
    },

    "TCS": {
        "symbol": "TCS.NS",
        "aliases": ["tcs", "tata consultancy services"]
    },

    "Infosys": {
        "symbol": "INFY.NS",
        "aliases": ["infosys"]
    },

    "HDFC Bank": {
        "symbol": "HDFCBANK.NS",
        "aliases": ["hdfc bank"]
    },

    "Yes Bank": {
        "symbol": "YESBANK.NS",
        "aliases": ["yes bank"]
    },

    "Suzlon Energy": {
        "symbol": "SUZLON.NS",
        "aliases": ["suzlon energy", "suzlon"]
    },

    "State Bank of India": {
        "symbol": "SBIN.NS",
        "aliases": ["state bank of india", "sbi"]
    },

    "ICICI Bank": {
        "symbol": "ICICIBANK.NS",
        "aliases": ["icici bank"]
    },

    "Apple": {
        "symbol": "AAPL",
        "aliases": ["apple inc", "apple"]
    },

    "Tesla": {
        "symbol": "TSLA",
        "aliases": ["tesla"]
    },

    "Microsoft": {
        "symbol": "MSFT",
        "aliases": ["microsoft"]
    },

    "Nifty 50": {
        "symbol": "^NSEI",
        "aliases": ["nifty 50"]
    },

    "Nifty Bank": {
        "symbol": "^NSEBANK",
        "aliases": ["nifty bank", "bank nifty"]
    },

    "Sensex": {
        "symbol": "^BSESN",
        "aliases": ["sensex"]
    }
}

def detect_companies(text):

    results = []

    for company, details in COMPANIES.items():

        for alias in details["aliases"]:

            pattern = r"\b" + re.escape(alias) + r"\b"

            if re.search(pattern, text, re.IGNORECASE):

                results.append({
                    "company": company,
                    "symbol": details["symbol"]
                })

                break

    return results