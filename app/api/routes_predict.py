from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import PredictionLog
from app.db.session import get_db
from app.schemas.predict import (
    BatchPredictItem,
    BatchPredictRequest,
    BatchPredictResponse,
    PredictRequest,
    PredictResponse,
)
from app.services.inference import inference_service

router = APIRouter(prefix="/api/v1", tags=["prediction"])


@router.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest, db: Session = Depends(get_db)):
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Input text cannot be empty.")

    result = inference_service.predict(text)

    log = PredictionLog(
        input_text=result.input_text,
        cleaned_text=result.cleaned_text,
        predicted_label=result.predicted_label,
        spam_probability=result.spam_probability,
        ham_probability=result.ham_probability,
    )
    db.add(log)
    db.commit()

    return PredictResponse(
        input_text=result.input_text,
        cleaned_text=result.cleaned_text,
        predicted_label=result.predicted_label,
        spam_probability=result.spam_probability,
        ham_probability=result.ham_probability,
        threshold=settings.SPAM_THRESHOLD,
        confidence_band=result.confidence_band,
        language_hint=result.language_hint,
    )


@router.post("/predict/batch", response_model=BatchPredictResponse)
def batch_predict(payload: BatchPredictRequest, db: Session = Depends(get_db)):
    if not payload.texts:
        raise HTTPException(status_code=400, detail="texts list cannot be empty.")

    results = []
    for text in payload.texts:
        clean_input = text.strip()
        if not clean_input:
            continue

        result = inference_service.predict(clean_input)

        log = PredictionLog(
            input_text=result.input_text,
            cleaned_text=result.cleaned_text,
            predicted_label=result.predicted_label,
            spam_probability=result.spam_probability,
            ham_probability=result.ham_probability,
        )
        db.add(log)

        results.append(
            BatchPredictItem(
                input_text=result.input_text,
                cleaned_text=result.cleaned_text,
                predicted_label=result.predicted_label,
                spam_probability=result.spam_probability,
                ham_probability=result.ham_probability,
                confidence_band=result.confidence_band,
                language_hint=result.language_hint,
            )
        )

    db.commit()
    return BatchPredictResponse(results=results)