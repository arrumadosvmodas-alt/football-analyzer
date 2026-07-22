from football_analyzer.services.analytics import PoissonEngine


def test_probabilities_are_bounded_and_1x2_sums_near_one():
    result = PoissonEngine().probabilities(1.6, 1.2)
    assert all(0 <= value <= 1 for value in result.values())
    assert abs(result["home_win"] + result["draw"] + result["away_win"] - 1) < 0.001


def test_ranking_uses_expected_value():
    ranked = PoissonEngine().rank(1.6, 1.2, {"home_win": 2.2, "draw": 3.4, "away_win": 3.8, "over_2_5": 1.95, "btts": 1.9})
    assert ranked == sorted(ranked, key=lambda item: item.ev, reverse=True)
    assert ranked[0].ev >= ranked[-1].ev
