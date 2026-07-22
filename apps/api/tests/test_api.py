from fastapi.testclient import TestClient
from football_analyzer.main import app
client = TestClient(app)
def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "version": "0.2.0"}
def test_preview_returns_ranked_opportunities():
    response = client.post("/analyses/preview", json={"home_xg":1.6,"away_xg":1.2,"odds":{"home_win":2.2,"draw":3.4,"away_win":3.8,"over_2_5":1.95,"btts":1.9}})
    assert response.status_code == 200
    items = response.json()["opportunities"]
    assert len(items) == 5
    assert items == sorted(items, key=lambda item: item["ev"], reverse=True)
def test_preview_rejects_invalid_xg():
    assert client.post("/analyses/preview", json={"home_xg":0,"away_xg":1.2,"odds":{"draw":3.4}}).status_code == 422
