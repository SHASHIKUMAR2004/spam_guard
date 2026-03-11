from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


class PredictResponse(BaseModel):
    input_text: str
    cleaned_text: str
    predicted_label: str
    spam_probability: float
    ham_probability: float
    threshold: float
    confidence_band: str
    language_hint: str


class BatchPredictRequest(BaseModel):
    texts: list[str]


class BatchPredictItem(BaseModel):
    input_text: str
    cleaned_text: str
    predicted_label: str
    spam_probability: float
    ham_probability: float
    confidence_band: str
    language_hint: str


class BatchPredictResponse(BaseModel):
    results: list[BatchPredictItem]