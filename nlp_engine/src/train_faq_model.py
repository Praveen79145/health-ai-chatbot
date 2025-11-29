import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
import joblib
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "faq_health.csv"
MODEL_DIR = Path(__file__).resolve().parent.parent / "models"
MODEL_DIR.mkdir(exist_ok=True)

def train():
    df = pd.read_csv(DATA_PATH)

    questions = df["question"].astype(str).tolist()
    answers = df["answer"].astype(str).tolist()

    vectorizer = TfidfVectorizer(stop_words="english")
    X = vectorizer.fit_transform(questions)

    nn = NearestNeighbors(n_neighbors=1, metric="cosine")
    nn.fit(X)

    joblib.dump(vectorizer, MODEL_DIR / "faq_vectorizer.joblib")
    joblib.dump(nn, MODEL_DIR / "faq_nn.joblib")
    joblib.dump(answers, MODEL_DIR / "faq_answers.joblib")

    print(f"Trained on {len(questions)} Q&A pairs.")

if __name__ == "__main__":
    train()
