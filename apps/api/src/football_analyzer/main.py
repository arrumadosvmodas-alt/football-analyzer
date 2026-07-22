from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from football_analyzer.services.analytics import PoissonEngine
from football_analyzer.services.fixtures import available_dates, fixture_by_id, fixtures_for, parse_day
from football_analyzer.services.intelligence import ScenarioIntelligence

app = FastAPI(title="Football Analyzer API", version="0.5.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


class ScenarioRequest(BaseModel):
    home_xg: float
    away_xg: float


class FixtureAnalysisRequest(BaseModel):
    fixture_id: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy", "version": "0.5.0"}


@app.get("/fixtures")
def fixtures(date: str | None = Query(default=None)) -> dict[str, object]:
    day = parse_day(date)
    items = fixtures_for(day)
    provider_name = items[0].source if items else "Indisponivel"
    quality = items[0].data_quality if items else "empty"
    return {
        "date": day.isoformat(),
        "dates": available_dates(),
        "source": provider_name,
        "data_quality": quality,
        "fixtures": [item.model_dump() for item in items],
    }


@app.post("/scenarios/preview")
def preview(payload: ScenarioRequest) -> dict[str, object]:
    ranked = PoissonEngine().scenarios(payload.home_xg, payload.away_xg)
    return {"model_version": "scenario-poisson-v1", "scenarios": [_serialize(item) for item in ranked]}


@app.post("/analyses/fixture")
def fixture_analysis(payload: FixtureAnalysisRequest) -> dict[str, object]:
    fixture = fixture_by_id(payload.fixture_id)
    if fixture is None:
        raise HTTPException(status_code=404, detail="Fixture not found")
    return ScenarioIntelligence().analyze_fixture(fixture)


def _serialize(item) -> dict[str, object]:
    return {
        "market": item.market,
        "selection": item.selection,
        "probability": round(item.probability, 6),
        "confidence": round(item.confidence, 6),
        "insight": item.insight,
    }
