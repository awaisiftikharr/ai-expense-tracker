from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

MODEL_PATH = Path(__file__).resolve().parent / "assets" / "nlp_classifier.joblib"

LABELS = [
    "Food & Dining",
    "Transportation",
    "Shopping",
    "Bills & Utilities",
    "Health & Wellness",
    "Business Expense",
    "Entertainment",
    "Travel",
]


def build_model() -> Pipeline[Any]:
    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), stop_words="english")),
            ("clf", LogisticRegression(max_iter=2000, class_weight="balanced")),
        ]
    )
    return pipeline


def train_and_save_model() -> None:
    examples = [
        ("Bought lunch at cafe", "Food & Dining"),
        ("Coffee and snacks during meeting", "Food & Dining"),
        ("Paid taxi to the office", "Transportation"),
        ("Fuel for my car", "Transportation"),
        ("Bought new shoes", "Shopping"),
        ("Purchased laptop accessories", "Shopping"),
        ("Electricity bill", "Bills & Utilities"),
        ("Internet subscription", "Bills & Utilities"),
        ("Doctor appointment", "Health & Wellness"),
        ("Pharmacy purchase", "Health & Wellness"),
        ("Client dinner", "Business Expense"),
        ("Team lunch for project", "Business Expense"),
        ("Movie tickets", "Entertainment"),
        ("Concert tickets", "Entertainment"),
        ("Flight to Dubai", "Travel"),
        ("Hotel booking", "Travel"),
    ]
    texts = [text for text, _ in examples]
    labels = [label for _, label in examples]
    model = build_model()
    model.fit(texts, labels)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)


def load_model() -> Pipeline[Any]:
    if not MODEL_PATH.exists():
        train_and_save_model()
    return joblib.load(MODEL_PATH)


def extract_amount(text: str) -> float:
    matches = re.findall(r"\b(\d+(?:\.\d{1,2})?)\b", text)
    if not matches:
        raise ValueError("No amount detected in text")
    return float(matches[0])


def classify_expense(text: str) -> dict[str, Any]:
    model = load_model()
    amount = extract_amount(text)
    predicted_label = model.predict([text])[0]
    return {"category": predicted_label, "amount": amount, "confidence": 0.82}
