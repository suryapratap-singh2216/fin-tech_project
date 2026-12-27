# fin-tech_project

An AI-powered financial news sentiment and historical market risk analysis application using Machine Learning and FinBERT.

## Installation

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

Install all required dependencies:

```bash
pip install -r requirements.txt
```

If the saved model is unavailable, run the data preprocessing and model-training notebooks first.

## How to Run

**Terminal 1 — Backend**

```bash
python -m uvicorn app.main:app --port 8000
```

**Terminal 2 — Frontend**

```bash
python -m streamlit run frontend/dashboard.py
```

Keep both terminals running.

Open http://localhost:8501

## Output

Enter financial news and a stock symbol to obtain:

- ML sentiment: Positive, Negative or Neutral
- FinBERT sentiment and confidence score
- Latest available stock closing price
- Historical market volatility

## Tech Stack

Python | Pandas | NumPy | NLP | SVM | PyTorch | FinBERT | FastAPI | Streamlit | yfinance
