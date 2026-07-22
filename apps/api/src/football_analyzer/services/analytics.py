from dataclasses import dataclass
from math import exp, factorial


@dataclass(frozen=True)
class MarketScenario:
    market: str
    selection: str
    probability: float
    confidence: float
    insight: str


class PoissonEngine:
    def __init__(self, max_goals: int = 10):
        self.max_goals = max_goals

    @staticmethod
    def poisson(goals: int, expected: float) -> float:
        if expected <= 0:
            raise ValueError("expected goals must be positive")
        return exp(-expected) * expected**goals / factorial(goals)

    def score_matrix(self, home_xg: float, away_xg: float) -> list[list[float]]:
        return [
            [self.poisson(h, home_xg) * self.poisson(a, away_xg) for a in range(self.max_goals + 1)]
            for h in range(self.max_goals + 1)
        ]

    def probabilities(self, home_xg: float, away_xg: float) -> dict[str, float]:
        matrix = self.score_matrix(home_xg, away_xg)
        size = len(matrix)
        total_xg = home_xg + away_xg
        diff = home_xg - away_xg
        home = sum(matrix[h][a] for h in range(size) for a in range(size) if h > a)
        draw = sum(matrix[g][g] for g in range(size))
        away = sum(matrix[h][a] for h in range(size) for a in range(size) if h < a)
        over05 = sum(matrix[h][a] for h in range(size) for a in range(size) if h + a >= 1)
        over15 = sum(matrix[h][a] for h in range(size) for a in range(size) if h + a >= 2)
        over25 = sum(matrix[h][a] for h in range(size) for a in range(size) if h + a >= 3)
        over35 = sum(matrix[h][a] for h in range(size) for a in range(size) if h + a >= 4)
        under25 = sum(matrix[h][a] for h in range(size) for a in range(size) if h + a <= 2)
        under35 = sum(matrix[h][a] for h in range(size) for a in range(size) if h + a <= 3)
        btts = sum(matrix[h][a] for h in range(1, size) for a in range(1, size))
        no_btts = 1 - btts
        home_or_draw = home + draw
        away_or_draw = away + draw
        home_over15 = sum(matrix[h][a] for h in range(size) for a in range(size) if h > a and h + a >= 2)
        away_over15 = sum(matrix[h][a] for h in range(size) for a in range(size) if h < a and h + a >= 2)
        first_half_goal = 1 - exp(-total_xg * 0.46)
        late_goal = 1 - exp(-total_xg * 0.18)
        home_goal = 1 - exp(-home_xg)
        away_goal = 1 - exp(-away_xg)
        home_over15_goals = 1 - self.poisson(0, home_xg) - self.poisson(1, home_xg)
        away_over15_goals = 1 - self.poisson(0, away_xg) - self.poisson(1, away_xg)
        over_corners85 = min(0.88, max(0.28, 0.48 + total_xg * 0.09 + abs(diff) * 0.03))
        over_corners95 = min(0.78, max(0.18, over_corners85 - 0.11))
        over_cards45 = min(0.82, max(0.30, 0.49 + abs(diff) * 0.06 + max(0, 2.8 - total_xg) * 0.04))
        over_cards55 = min(0.72, max(0.20, over_cards45 - 0.12))
        return {
            "home_win": home,
            "draw": draw,
            "away_win": away,
            "home_or_draw": home_or_draw,
            "away_or_draw": away_or_draw,
            "over_0_5": over05,
            "over_1_5": over15,
            "over_2_5": over25,
            "over_3_5": over35,
            "under_2_5": under25,
            "under_3_5": under35,
            "btts": btts,
            "no_btts": no_btts,
            "home_goal": home_goal,
            "away_goal": away_goal,
            "home_over_1_5_goals": home_over15_goals,
            "away_over_1_5_goals": away_over15_goals,
            "home_win_over_1_5": home_over15,
            "away_win_over_1_5": away_over15,
            "first_half_goal": first_half_goal,
            "late_goal": late_goal,
            "over_8_5_corners": over_corners85,
            "over_9_5_corners": over_corners95,
            "over_4_5_cards": over_cards45,
            "over_5_5_cards": over_cards55,
        }

    def scenarios(self, home_xg: float, away_xg: float, limit: int = 8) -> list[MarketScenario]:
        probabilities = self.probabilities(home_xg, away_xg)
        names = {
            "home_win": "Vitoria do mandante",
            "draw": "Empate",
            "away_win": "Vitoria do visitante",
            "home_or_draw": "Mandante ou empate",
            "away_or_draw": "Visitante ou empate",
            "over_0_5": "Mais de 0,5 gol",
            "over_1_5": "Mais de 1,5 gols",
            "over_2_5": "Mais de 2,5 gols",
            "over_3_5": "Mais de 3,5 gols",
            "under_2_5": "Menos de 2,5 gols",
            "under_3_5": "Menos de 3,5 gols",
            "btts": "Ambas marcam",
            "no_btts": "Ambas nao marcam",
            "home_goal": "Mandante marca",
            "away_goal": "Visitante marca",
            "home_over_1_5_goals": "Mandante mais de 1,5 gols",
            "away_over_1_5_goals": "Visitante mais de 1,5 gols",
            "home_win_over_1_5": "Mandante vence e +1,5 gols",
            "away_win_over_1_5": "Visitante vence e +1,5 gols",
            "first_half_goal": "Gol no primeiro tempo",
            "late_goal": "Gol apos 75 minutos",
            "over_8_5_corners": "Mais de 8,5 escanteios",
            "over_9_5_corners": "Mais de 9,5 escanteios",
            "over_4_5_cards": "Mais de 4,5 cartoes",
            "over_5_5_cards": "Mais de 5,5 cartoes",
        }
        ranked = [
            MarketScenario(
                market=market,
                selection=names[market],
                probability=probability,
                confidence=self._confidence(probability, home_xg, away_xg),
                insight=self._insight(market, probability, home_xg, away_xg),
            )
            for market, probability in probabilities.items()
        ]
        return sorted(ranked, key=lambda item: (item.probability, item.confidence), reverse=True)[:limit]

    def rank(self, home_xg: float, away_xg: float, odds: dict[str, float]) -> list[MarketScenario]:
        return self.scenarios(home_xg, away_xg, limit=8)

    @staticmethod
    def _confidence(probability: float, home_xg: float, away_xg: float) -> float:
        xg_quality = min(1.0, (home_xg + away_xg) / 3.2)
        return min(0.99, probability * 0.82 + xg_quality * 0.18)

    @staticmethod
    def _insight(market: str, probability: float, home_xg: float, away_xg: float) -> str:
        total = home_xg + away_xg
        if market.startswith("over") or market in {"btts", "first_half_goal", "late_goal"}:
            return f"Cenario puxado por expectativa ofensiva total de {total:.2f} xG."
        if market.startswith("under") or market == "no_btts":
            return f"Cenario ganha forca quando o ritmo projetado fica controlado em {total:.2f} xG."
        if "home" in market:
            return f"Mandante tem projecao ofensiva de {home_xg:.2f} xG contra {away_xg:.2f} xG do visitante."
        if "away" in market:
            return f"Visitante aparece competitivo com {away_xg:.2f} xG projetado."
        if "cards" in market:
            return "Cenario estimado por equilibrio tecnico e tendencia de jogo disputado."
        if "corners" in market:
            return "Cenario estimado por volume ofensivo esperado das equipes."
        return f"Probabilidade modelada em {probability * 100:.1f}%."
