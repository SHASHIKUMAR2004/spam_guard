import os
import pickle
from dataclasses import dataclass

from tensorflow.keras.models import load_model

from app.core.config import settings


@dataclass
class LoadedArtifacts:
    model: object
    tokenizer: object
    tfidf_vectorizer: object


def _artifact_path(filename: str) -> str:
    return os.path.join(settings.MODEL_DIR, filename)


def load_artifacts() -> LoadedArtifacts:
    model_path = _artifact_path(settings.MODEL_FILE)
    tokenizer_path = _artifact_path(settings.TOKENIZER_FILE)
    tfidf_path = _artifact_path(settings.TFIDF_FILE)

    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")
    if not os.path.exists(tokenizer_path):
        raise FileNotFoundError(f"Tokenizer file not found: {tokenizer_path}")
    if not os.path.exists(tfidf_path):
        raise FileNotFoundError(f"TF-IDF file not found: {tfidf_path}")

    model = load_model(model_path)

    with open(tokenizer_path, "rb") as f:
        tokenizer = pickle.load(f)

    with open(tfidf_path, "rb") as f:
        tfidf_vectorizer = pickle.load(f)

    return LoadedArtifacts(
        model=model,
        tokenizer=tokenizer,
        tfidf_vectorizer=tfidf_vectorizer,
    )