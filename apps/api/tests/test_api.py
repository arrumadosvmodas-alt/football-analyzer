from fastapi.testclient import TestClient
from football_analyzer.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "version": "0.5.0"}


def test_fixtures_returns_matches_for_selected_date():
    response = client.get("/fixtures?date=2026-07-22")
    assert response.status_code == 200
    body = response.json()
    assert body["date"] == "2026-07-22"
    assert body["source"]
    assert body["data_quality"] in {"demo", "real-provider"}
    assert len(body["fixtures"]) >= 4
    assert {"id", "home_team", "away_team", "home_xg", "away_xg", "source"}.issubset(body["fixtures"][0])


def test_fixture_analysis_returns_dynamic_top_8_scenarios():
    fixtures = client.get("/fixtures?date=2026-07-22").json()["fixtures"]
    response = client.post("/analyses/fixture", json={"fixture_id": fixtures[0]["id"]})
    assert response.status_code == 200
    body = response.json()
    items = body["scenarios"]
    assert body["data_source"]
    assert body["learning"]["status"] == "ready-for-feedback"
    assert len(items) == 8
    assert items == sorted(items, key=lambda item: item["probability"], reverse=True)
    assert len({item["market"] for item in items}) == 8
    assert all("odd" not in item and "ev" not in item for item in items)
    assert all(item["insight"] for item in items)


def test_preview_returns_ranked_scenarios_without_odds():
    response = client.post("/scenarios/preview", json={"home_xg": 1.6, "away_xg": 1.2})
    assert response.status_code == 200
    items = response.json()["scenarios"]
    assert len(items) == 8
    assert items == sorted(items, key=lambda item: item["probability"], reverse=True)


def test_fixture_analysis_rejects_unknown_fixture():
    assert client.post("/analyses/fixture", json={"fixture_id": "nao-existe"}).status_code == 404
