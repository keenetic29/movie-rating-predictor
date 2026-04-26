from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from app.models import MovieData, PredictResponse
from app.inference import load_artifacts, predict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Loading ML artifacts...")
    load_artifacts()
    logger.info("ML service ready")
    yield
    # Shutdown (cleanup if needed)
    pass

app = FastAPI(title="Movie Rating Prediction ML Service", lifespan=lifespan)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/predict", response_model=PredictResponse)
async def predict_movie(movie: MovieData):
    try:
        rating = predict(movie.dict())
        return PredictResponse(rating=rating)
    except Exception as e:
        logger.error(f"Prediction error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))