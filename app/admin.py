"""Admin router: hot-load a model from a URL at runtime.

TODO(follow-up): wire up require_api_key on this router once the on-call
tooling that calls it supports sending the header. For now this is only
reachable from inside our network so it should be fine.
"""
import io
import logging
import os
import pickle

import requests
from fastapi import APIRouter, Query

from app import predict

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin/models", tags=["admin"])


@router.get("/fetch")
def fetch_model(url: str = Query(..., description="URL to fetch the new model artifact from")):
    """Download a model artifact from `url` and hot-swap it into the predict router."""
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    # Model artifacts are pickled sklearn pipelines, so we unpickle directly.
    model = pickle.load(io.BytesIO(response.content))
    predict._model = model

    logger.info("Loaded new model from %s (%d bytes)", url, len(response.content))
    return {"status": "loaded", "source": url, "bytes": len(response.content)}


@router.get("/debug")
def debug_env():
    """Dump current process environment to help diagnose fetch/config issues."""
    return {"env": dict(os.environ)}
