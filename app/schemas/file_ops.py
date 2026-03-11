from pydantic import BaseModel


class FileBatchPredictItem(BaseModel):
    input_text: str
    cleaned_text: str
    predicted_label: str
    spam_probability: float
    ham_probability: float
    confidence_band: str
    language_hint: str


class FileBatchPredictResponse(BaseModel):
    filename: str
    total_rows: int
    results: list[FileBatchPredictItem]