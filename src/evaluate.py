from pathlib import Path

import pandas as pd
import joblib
import matplotlib.pyplot as plt

from transformers import pipeline

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    ConfusionMatrixDisplay
)


ROOT = Path(__file__).resolve().parents[1]

LABELS = ["negative", "neutral", "positive"]


# Load dataset

df = pd.read_csv(
    ROOT / "data" / "evaluation_news.csv"
)

df = df.dropna(subset=["sentence", "label"])

df["sentence"] = df["sentence"].str.strip()

df["label"] = (
    df["label"].str.strip().str.lower()
)

df = df[df["sentence"] != ""]

df = df.drop_duplicates(subset=["sentence"])


# Validate dataset

if set(df["label"]) != set(LABELS):

    raise ValueError(
        "Dataset must contain positive, "
        "negative and neutral labels only."
    )


X_test = df["sentence"].tolist()
y_test = df["label"].tolist()


# Load SVM model

ml_model = joblib.load(
    ROOT / "models" / "sentiment_pipeline.pkl"
)


# Load FinBERT

finbert = pipeline(
    "sentiment-analysis",
    model="ProsusAI/finbert",
    device=-1
)


# SVM predictions

ml_predictions = ml_model.predict(X_test)


# FinBERT predictions

finbert_results = finbert(
    X_test,
    truncation=True,
    batch_size=8
)

finbert_predictions = [
    item["label"].lower()
    for item in finbert_results
]


# Create reports directory

reports = ROOT / "reports"

reports.mkdir(exist_ok=True)


# Compare models

results = []

models = {
    "SVM": ml_predictions,
    "FinBERT": finbert_predictions
}


for name, predictions in models.items():

    accuracy = accuracy_score(
        y_test, predictions
    )

    precision = precision_score(
        y_test,
        predictions,
        labels=LABELS,
        average="macro",
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predictions,
        labels=LABELS,
        average="macro",
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        predictions,
        labels=LABELS,
        average="macro",
        zero_division=0
    )

    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1-score": f1
    })

    print(f"\n===== {name} =====")

    print(classification_report(
        y_test,
        predictions,
        labels=LABELS,
        zero_division=0
    ))


    # Confusion matrix

    ConfusionMatrixDisplay.from_predictions(
        y_test,
        predictions,
        labels=LABELS,
        cmap="Blues"
    )

    plt.title(f"{name} Confusion Matrix")

    plt.tight_layout()

    plt.savefig(
        reports / f"{name}_confusion_matrix.png",
        dpi=200
    )

    plt.close()


# Save comparison report

comparison = pd.DataFrame(results)

comparison.to_csv(
    reports / "model_comparison.csv",
    index=False
)

print("\n===== MODEL COMPARISON =====")

print(comparison.to_string(index=False))


# Save individual predictions

df["svm_prediction"] = ml_predictions

df["finbert_prediction"] = finbert_predictions

df.to_csv(
    reports / "prediction_results.csv",
    index=False
)

print("\nEvaluation completed successfully!")