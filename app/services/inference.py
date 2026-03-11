from dataclasses import dataclass

import numpy as np
from tensorflow.keras.utils import pad_sequences

from app.core.config import settings
from app.services.language_hint import detect_language_hint
from app.services.loader import LoadedArtifacts, load_artifacts
from app.services.preprocessing import normalize_text


@dataclass
class PredictionResult:
    input_text: str
    cleaned_text: str
    predicted_label: str
    spam_probability: float
    ham_probability: float
    confidence_band: str
    language_hint: str


class SpamInferenceService:
    def __init__(self) -> None:
        self._artifacts: LoadedArtifacts | None = None

    @property
    def is_loaded(self) -> bool:
        return self._artifacts is not None

    def load(self) -> None:
        if self._artifacts is None:
            self._artifacts = load_artifacts()

    def _get_confidence_band(self, spam_probability: float) -> str:
        distance = abs(spam_probability - settings.SPAM_THRESHOLD)

        if distance >= 0.40:
            return "very high"
        if distance >= 0.25:
            return "high"
        if distance >= 0.12:
            return "medium"
        return "low"

    def predict(self, text: str) -> PredictionResult:
        if self._artifacts is None:
            self.load()

        if text is None or not text.strip():
            raise ValueError("Input text cannot be empty.")

        assert self._artifacts is not None

        cleaned_text = normalize_text(text)
        language_hint = detect_language_hint(text)

        sequence = self._artifacts.tokenizer.texts_to_sequences([cleaned_text])
        padded_sequence = pad_sequences(
            sequence,
            maxlen=settings.MAX_SEQUENCE_LENGTH,
            padding="post",
        )

        tfidf_feature = self._artifacts.tfidf_vectorizer.transform([cleaned_text]).toarray()

        raw_pred = self._artifacts.model.predict(
            [padded_sequence, tfidf_feature],
            verbose=0,
        )[0][0]

        spam_probability = float(np.clip(raw_pred, 0.0, 1.0))
        ham_probability = float(1.0 - spam_probability)

        predicted_label = (
            "Spam Message"
            if spam_probability >= settings.SPAM_THRESHOLD
            else "Ham (Non-Spam) Message"
        )

        confidence_band = self._get_confidence_band(spam_probability)

        return PredictionResult(
            input_text=text,
            cleaned_text=cleaned_text,
            predicted_label=predicted_label,
            spam_probability=spam_probability,
            ham_probability=ham_probability,
            confidence_band=confidence_band,
            language_hint=language_hint,
        )


inference_service = SpamInferenceService()