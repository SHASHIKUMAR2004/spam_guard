from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    APP_NAME: str = "Spam Guard V2"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 8000

    DATABASE_URL: str = "sqlite:///./spam_guard.db"

    MODEL_DIR: str = "./models"
    MODEL_FILE: str = "hybrid_cnn_lstm_spam_detector.keras"
    TOKENIZER_FILE: str = "tokenizer.pkl"
    TFIDF_FILE: str = "tfidf_vectorizer.pkl"

    MAX_SEQUENCE_LENGTH: int = 145
    SPAM_THRESHOLD: float = 0.50


settings = Settings()