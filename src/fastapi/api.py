import logging
import threading
import time
import uuid
from collections import Counter

from fastapi import FastAPI, HTTPException
from src.fastapi.config import LOGS_DIR, REGISTRY_PATH
from src.fastapi.registry import ModelRegistry
from src.fastapi.schemas import HealthResponse, PredictionRequest, PredictionResponse

LOGS_DIR.mkdir(exist_ok=True)
logging.basicConfig(
    filename=LOGS_DIR / "service.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("lab6")

app = FastAPI(title="California Housing Model Service", version="1.0")
registry = ModelRegistry(REGISTRY_PATH)
metrics_lock = threading.Lock()
metrics = Counter()
started_at = time.time()


@app.get("/health", response_model=HealthResponse)
def health():
    return {"status": "ok", "active_version": registry.active_version()}


@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest):
    request_id = str(uuid.uuid4())
    started = time.perf_counter()
    try:
        values = [getattr(request, name) for name in request.model_fields]
        prediction, version = registry.predict(values)
        elapsed = time.perf_counter() - started
        with metrics_lock:
            metrics["requests_total"] += 1
            metrics["requests_success"] += 1
            metrics["prediction_seconds_sum"] += elapsed
        logger.info(
            "prediction_success request_id=%s version=%s latency=%.6f",
            request_id,
            version,
            elapsed,
        )
        return {
            "prediction": prediction,
            "model_version": version,
            "request_id": request_id,
        }
    except RuntimeError as exc:
        with metrics_lock:
            metrics["requests_total"] += 1
            metrics["requests_failed"] += 1
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/metrics")
def get_metrics():
    with metrics_lock:
        result = dict(metrics)
    result["uptime_seconds"] = round(time.time() - started_at, 3)
    result["active_version"] = registry.active_version()
    return result


@app.get("/models")
def models():
    return {
        "active_version": registry.active_version(),
        "versions": registry.list_models(),
    }


@app.post("/promote/{version}")
def promote(version: str):
    try:
        registry.promote(version)
        logger.info("model_promoted version=%s", version)
        return {"active_version": registry.active_version(), "status": "рабочая"}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/rollback")
def rollback():
    try:
        version = registry.rollback()
        logger.info("model_rollback active_version=%s", version)
        return {"active_version": version, "status": "рабочая"}
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
