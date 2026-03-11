import csv
import io

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.db.models import PredictionLog
from app.db.session import get_db
from app.schemas.file_ops import FileBatchPredictItem, FileBatchPredictResponse
from app.services.export_service import build_predictions_csv
from app.services.inference import inference_service

router = APIRouter(prefix="/files", tags=["file-ops"])


@router.post("/predict-csv", response_model=FileBatchPredictResponse)
async def predict_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")

    content = await file.read()
    decoded = content.decode("utf-8", errors="ignore")
    reader = csv.DictReader(io.StringIO(decoded))

    if "text" not in (reader.fieldnames or []):
        raise HTTPException(status_code=400, detail="CSV must contain a 'text' column.")

    results = []
    total_rows = 0

    for row in reader:
        total_rows += 1
        text = (row.get("text") or "").strip()
        if not text:
            continue

        result = inference_service.predict(text)

        log = PredictionLog(
            input_text=result.input_text,
            cleaned_text=result.cleaned_text,
            predicted_label=result.predicted_label,
            spam_probability=result.spam_probability,
            ham_probability=result.ham_probability,
        )
        db.add(log)

        results.append(
            FileBatchPredictItem(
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

    return FileBatchPredictResponse(
        filename=file.filename,
        total_rows=total_rows,
        results=results,
    )


@router.get("/export-predictions")
def export_predictions(db: Session = Depends(get_db)):
    rows = db.query(PredictionLog).order_by(PredictionLog.created_at.desc()).all()

    csv_rows = [
        {
            "input_text": row.input_text,
            "cleaned_text": row.cleaned_text,
            "predicted_label": row.predicted_label,
            "spam_probability": row.spam_probability,
            "ham_probability": row.ham_probability,
            "confidence_band": "high" if abs(row.spam_probability - 0.5) >= 0.25 else "low",
            "language_hint": "unknown",
            "created_at": row.created_at.isoformat() if row.created_at else "",
        }
        for row in rows
    ]

    csv_content = build_predictions_csv(csv_rows)

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=prediction_logs.csv"},
    )