from dataclasses import dataclass

from football_analyzer.services.analytics import MarketScenario, PoissonEngine
from football_analyzer.services.fixtures import Fixture


@dataclass(frozen=True)
class AnalysisMemory:
    sample_size: int = 0
    calibration_factor: float = 1.0
    notes: tuple[str, ...] = ()


class ScenarioIntelligence:
    def __init__(self, engine: PoissonEngine | None = None, memory: AnalysisMemory | None = None):
        self.engine = engine or PoissonEngine()
        self.memory = memory or AnalysisMemory()

    def analyze_fixture(self, fixture: Fixture) -> dict[str, object]:
        home_xg, away_xg = self._calibrated_xg(fixture)
        scenarios = self.engine.scenarios(home_xg, away_xg)
        adjusted = [self._apply_context(item, fixture) for item in scenarios]
        ranked = sorted(adjusted, key=lambda item: (item.probability, item.confidence), reverse=True)[:8]
        return {
            "model_version": "scenario-ai-v1",
            "data_source": fixture.source,
            "data_quality": fixture.data_quality,
            "learning": {
                "status": "ready-for-feedback",
                "sample_size": self.memory.sample_size,
                "calibration_factor": self.memory.calibration_factor,
                "notes": list(self.memory.notes),
            },
            "fixture": fixture.model_dump(),
            "scenarios": [self._serialize(item) for item in ranked],
        }

    def _calibrated_xg(self, fixture: Fixture) -> tuple[float, float]:
        home = fixture.home_xg
        away = fixture.away_xg
        home += (fixture.home_stats.form_score - 0.5) * 0.24
        away += (fixture.away_stats.form_score - 0.5) * 0.20
        home += max(-0.18, min(0.18, (fixture.home_stats.shots_avg - fixture.away_stats.shots_avg) * 0.015))
        away += max(-0.18, min(0.18, (fixture.away_stats.shots_avg - fixture.home_stats.shots_avg) * 0.015))
        factor = self.memory.calibration_factor
        return max(0.25, home * factor), max(0.25, away * factor)

    def _apply_context(self, scenario: MarketScenario, fixture: Fixture) -> MarketScenario:
        probability = scenario.probability
        confidence = scenario.confidence
        if "corners" in scenario.market:
            corner_signal = (fixture.home_stats.corners_avg + fixture.away_stats.corners_avg) / 10
            probability = _blend(probability, min(0.9, max(0.25, corner_signal)), 0.35)
        if "cards" in scenario.market:
            card_signal = (fixture.home_stats.cards_avg + fixture.away_stats.cards_avg) / 5.2
            probability = _blend(probability, min(0.88, max(0.25, card_signal)), 0.35)
        confidence = min(0.99, confidence + (0.08 if fixture.data_quality == "real-provider" else 0.0))
        return MarketScenario(
            market=scenario.market,
            selection=scenario.selection,
            probability=probability,
            confidence=confidence,
            insight=f"{scenario.insight} Fonte: {fixture.source}.",
        )

    @staticmethod
    def _serialize(item: MarketScenario) -> dict[str, object]:
        return {
            "market": item.market,
            "selection": item.selection,
            "probability": round(item.probability, 6),
            "confidence": round(item.confidence, 6),
            "insight": item.insight,
        }


def _blend(base: float, signal: float, weight: float) -> float:
    return base * (1 - weight) + signal * weight
