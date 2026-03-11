from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    app_name: str