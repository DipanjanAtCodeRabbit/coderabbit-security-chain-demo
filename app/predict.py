"""Prediction router -- loads a single trusted model at startup."""
import joblib
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.auth import require_api_key
from app.settings import get_settings

router = APIRouter(prefix="/predict", tags=["predict"])

_model = None


def _load_trusted_model():
    global _model
    if _model is None:
        _model = joblib.load(get_settings().trusted_model_path)
    return _model


class PredictRequest(BaseModel):
    features: list[float]


@router.post("", dependencies=[Depends(require_api_key)])
def predict(req: PredictRequest):
    model = _load_trusted_model()
    return {"prediction": model.predict([req.features])[0]}
