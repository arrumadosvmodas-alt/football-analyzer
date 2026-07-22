from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from football_analyzer.services.analytics import PoissonEngine

app = FastAPI(title="Football Analyzer API", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

class AnalysisRequest(BaseModel):
    home_xg: float = Field(gt=0, le=6)
    away_xg: float = Field(gt=0, le=6)
    odds: dict[str, float]

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy", "version": "0.2.0"}

@app.post("/analyses/preview")
def preview(payload: AnalysisRequest) -> dict[str, object]:
    ranked = PoissonEngine().rank(payload.home_xg, payload.away_xg, payload.odds)
    return {
        "model_version": "poisson-v1",
        "opportunities": [
            {"market": item.market, "selection": item.selection, "probability": round(item.probability, 6), "odd": item.odd, "ev": round(item.ev, 6)}
            for item in ranked[:8]
        ],
    }
