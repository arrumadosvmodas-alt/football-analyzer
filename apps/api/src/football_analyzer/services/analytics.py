from dataclasses import dataclass
from math import exp, factorial


@dataclass(frozen=True)
class MarketOpportunity:
    market: str
    selection: str
    probability: float
    odd: float

    @property
    def ev(self) -> float:
        return self.probability * self.odd - 1


class PoissonEngine:
    def __init__(self, max_goals: int = 10):
        self.max_goals = max_goals

    @staticmethod
    def poisson(goals: int, expected: float) -> float:
        if expected <= 0:
            raise ValueError("expected goals must be positive")
        return exp(-expected) * expected**goals / factorial(goals)

    def score_matrix(self, home_xg: float, away_xg: float) -> list[list[float]]:
        return [[self.poisson(h, home_xg) * self.poisson(a, away_xg)
                 for a in range(self.max_goals + 1)] for h in range(self.max_goals + 1)]

    def probabilities(self, home_xg: float, away_xg: float) -> dict[str, float]:
        matrix = self.score_matrix(home_xg, away_xg)
        home = sum(matrix[h][a] for h in range(len(matrix)) for a in range(len(matrix)) if h > a)
        draw = sum(matrix[g][g] for g in range(len(matrix)))
        away = sum(matrix[h][a] for h in range(len(matrix)) for a in range(len(matrix)) if h < a)
        over25 = sum(matrix[h][a] for h in range(len(matrix)) for a in range(len(matrix)) if h + a >= 3)
        btts = sum(matrix[h][a] for h in range(1, len(matrix)) for a in range(1, len(matrix)))
        return {"home_win": home, "draw": draw, "away_win": away, "over_2_5": over25, "btts": btts}

    def rank(self, home_xg: float, away_xg: float, odds: dict[str, float]) -> list[MarketOpportunity]:
        probabilities = self.probabilities(home_xg, away_xg)
        names = {"home_win": "Vitória mandante", "draw": "Empate", "away_win": "Vitória visitante", "over_2_5": "Mais de 2,5 gols", "btts": "Ambas marcam"}
        items = [MarketOpportunity(key, names[key], probability, odds[key]) for key, probability in probabilities.items() if key in odds and odds[key] > 1]
        return sorted(items, key=lambda item: item.ev, reverse=True)
