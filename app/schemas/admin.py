from pydantic import BaseModel


class AnalyticsSummaryResponse(BaseModel):
    total_predictions: int
    spam_count: int
    ham_count: int
    spam_rate: float
    ham_rate: float
    avg_spam_probability: float