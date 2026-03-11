# Spam Guard V2

FastAPI-based multilingual spam detection system using the existing trained hybrid CNN + LSTM model.

## Setup

### 1. Create venv
python -m venv .venv

### 2. Activate
#### Windows
.venv\Scripts\activate

### 3. Install dependencies
pip install -r requirements.txt

### 4. Copy model artifacts
Put these inside `models/`:
- hybrid_cnn_lstm_spam_detector.keras
- tokenizer.pkl
- tfidf_vectorizer.pkl

### 5. Run
uvicorn app.main:app --reload

## URLs
- Home: http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health