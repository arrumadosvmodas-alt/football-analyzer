from football_analyzer.services.analytics import PoissonEngine
from football_analyzer.services.fixtures import DemoProvider
from football_analyzer.services.intelligence import ScenarioIntelligence


def test_probabilities_are_bounded_and_1x2_sums_near_one():
    result = PoissonEngine().probabilities(1.6, 1.2)
    assert all(0 <= value <= 1 for value in result.values())
    assert abs(result["home_win"] + result["draw"] + result["away_win"] - 1) < 0.001


def test_scenarios_are_ranked_by_probability():
    scenarios = PoissonEngine().scenarios(1.6, 1.2)
    assert scenarios == sorted(scenarios, key=lambda item: item.probability, reverse=True)
    assert scenarios[0].probability >= scenarios[-1].probability


def test_dynamic_top_selects_eight_from_broader_market_pool():
    scenarios = PoissonEngine().scenarios(1.9, 1.1)
    assert len(scenarios) == 8
    assert len({item.market for item in scenarios}) == 8
    assert all(item.insight for item in scenarios)


def test_intelligence_adds_source_and_learning_metadata():
    fixture = DemoProvider().fixtures_for(__import__("datetime").date(2026, 7, 22))[0]
    result = ScenarioIntelligence().analyze_fixture(fixture)
    assert result["data_source"] == fixture.source
    assert result["learning"]["status"] == "ready-for-feedback"
    assert len(result["scenarios"]) == 8
