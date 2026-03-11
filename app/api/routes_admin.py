from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models import PredictionLog
from app.db.session import get_db
from app.schemas.admin import AnalyticsSummaryResponse

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/summary", response_model=AnalyticsSummaryResponse)
def analytics_summary(db: Session = Depends(get_db)):
    total = db.query(func.count(PredictionLog.id)).scalar() or 0
    spam_count = (
        db.query(func.count(PredictionLog.id))
        .filter(PredictionLog.predicted_label == "Spam Message")
        .scalar()
        or 0
    )
    ham_count = total - spam_count
    avg_spam_probability = db.query(func.avg(PredictionLog.spam_probability)).scalar() or 0.0

    spam_rate = (spam_count / total) if total else 0.0
    ham_rate = (ham_count / total) if total else 0.0

    return AnalyticsSummaryResponse(
        total_predictions=total,
        spam_count=spam_count,
        ham_count=ham_count,
        spam_rate=float(spam_rate),
        ham_rate=float(ham_rate),
        avg_spam_probability=float(avg_spam_probability),
    )


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    try:
        total = db.query(func.count(PredictionLog.id)).scalar() or 0
        spam_count = (
            db.query(func.count(PredictionLog.id))
            .filter(PredictionLog.predicted_label == "Spam Message")
            .scalar()
            or 0
        )
        ham_count = total - spam_count
        avg_spam_probability = db.query(func.avg(PredictionLog.spam_probability)).scalar() or 0.0

        latest_logs = []
        if total > 0:
            latest_logs = (
                db.query(PredictionLog)
                .order_by(PredictionLog.created_at.desc())
                .limit(20)
                .all()
            )

        return templates.TemplateResponse(
            "dashboard.html",
            {
                "request": request,
                "total": total,
                "spam_count": spam_count,
                "ham_count": ham_count,
                "avg_spam_probability": float(avg_spam_probability),
                "latest_logs": latest_logs,
            },
        )
    except Exception as e:
        return templates.TemplateResponse(
            "dashboard.html",
            {
                "request": request,
                "total": 0,
                "spam_count": 0,
                "ham_count": 0,
                "avg_spam_probability": 0.0,
                "latest_logs": [],
                "error": f"Database error: {str(e)}"
            },
        )