from pathlib import Path
import csv
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

DATA_FILE = Path(__file__).parent / "data" / "training_tickets.csv"
_model = None

def _load_training_rows():
    rows = []
    with DATA_FILE.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            text = f"{row['subject']} {row['description']}".strip()
            if text and row["priority"] in {"low", "medium", "high"}:
                rows.append((text, row["priority"]))
    return rows

def get_model():
    global _model
    if _model is None:
        rows = _load_training_rows()
        model = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), stop_words="english", max_features=3000)),
            ("classifier", LogisticRegression(max_iter=500, class_weight="balanced")),
        ])
        model.fit([row[0] for row in rows], [row[1] for row in rows])
        _model = model
    return _model

def predict_priority(subject, description=""):
    text = re.sub(r"\s+", " ", f"{subject} {description}").strip()
    if not text:
        return "medium"
    return str(get_model().predict([text])[0])
