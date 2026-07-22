from datetime import date, datetime, timedelta, timezone
import os
from typing import Any

import httpx
from pydantic import BaseModel, Field


class TeamStats(BaseModel):
    goals_for_avg: float = 1.35
    goals_against_avg: float = 1.2
    form_score: float = 0.5
    shots_avg: float = 11.0
    corners_avg: float = 4.8
    cards_avg: float = 2.2


class Fixture(BaseModel):
    id: str
    provider: str = "demo"
    provider_fixture_id: int | None = None
    date: str
    league: str
    kickoff: str
    home_team: str
    away_team: str
    home_xg: float
    away_xg: float
    source: str = "Modelo demonstrativo"
    data_quality: str = "demo"
    home_stats: TeamStats = Field(default_factory=TeamStats)
    away_stats: TeamStats = Field(default_factory=TeamStats)


class FootballDataProvider:
    def fixtures_for(self, day: date) -> list[Fixture]:
        raise NotImplementedError

    def fixture_by_id(self, fixture_id: str) -> Fixture | None:
        raise NotImplementedError


class DemoProvider(FootballDataProvider):
    teams = [
        ("Flamengo", 1.74),
        ("Palmeiras", 1.68),
        ("Botafogo", 1.54),
        ("Fluminense", 1.39),
        ("Corinthians", 1.28),
        ("Sao Paulo", 1.33),
        ("Atletico Mineiro", 1.46),
        ("Gremio", 1.31),
        ("Bahia", 1.29),
        ("Cruzeiro", 1.36),
        ("Manchester City", 2.12),
        ("Arsenal", 1.92),
        ("Liverpool", 1.88),
        ("Chelsea", 1.58),
    ]
    leagues = ["Brasileirao", "Premier League", "Libertadores", "Copa do Brasil"]
    kickoffs = ["16:00", "18:30", "20:30", "21:00"]

    def fixtures_for(self, day: date) -> list[Fixture]:
        seed = day.toordinal()
        fixtures: list[Fixture] = []
        used: set[int] = set()
        for slot in range(6):
            home_index = (seed + slot * 3) % len(self.teams)
            away_index = (seed + slot * 5 + 4) % len(self.teams)
            while away_index == home_index or away_index in used:
                away_index = (away_index + 1) % len(self.teams)
            used.add(home_index)
            used.add(away_index)
            home_name, home_power = self.teams[home_index]
            away_name, away_power = self.teams[away_index]
            tempo = ((seed + slot) % 5 - 2) * 0.07
            home_xg = round(max(0.55, home_power * 0.92 + 0.23 + tempo), 2)
            away_xg = round(max(0.45, away_power * 0.82 - tempo), 2)
            fixtures.append(
                Fixture(
                    id=f"demo:{day.isoformat()}-{slot + 1}",
                    date=day.isoformat(),
                    league=self.leagues[(seed + slot) % len(self.leagues)],
                    kickoff=self.kickoffs[slot % len(self.kickoffs)],
                    home_team=home_name,
                    away_team=away_name,
                    home_xg=home_xg,
                    away_xg=away_xg,
                    source="Fallback demonstrativo",
                    data_quality="demo",
                    home_stats=self._stats(home_power, tempo),
                    away_stats=self._stats(away_power, -tempo),
                )
            )
        return fixtures

    def fixture_by_id(self, fixture_id: str) -> Fixture | None:
        if not fixture_id.startswith("demo:"):
            return None
        try:
            day_text = fixture_id.removeprefix("demo:").rsplit("-", 1)[0]
            day = parse_day(day_text)
        except ValueError:
            return None
        return next((fixture for fixture in self.fixtures_for(day) if fixture.id == fixture_id), None)

    @staticmethod
    def _stats(power: float, tempo: float) -> TeamStats:
        return TeamStats(
            goals_for_avg=round(max(0.6, power + tempo), 2),
            goals_against_avg=round(max(0.6, 2.25 - power - tempo / 2), 2),
            form_score=round(min(0.92, max(0.18, power / 2.25 + tempo / 4)), 2),
            shots_avg=round(8.0 + power * 2.5, 1),
            corners_avg=round(3.6 + power * 0.9, 1),
            cards_avg=round(2.7 - min(0.7, power / 4), 1),
        )


class ApiFootballProvider(FootballDataProvider):
    base_url = "https://v3.football.api-sports.io"

    def __init__(self, api_key: str, timeout: float = 12.0):
        self.api_key = api_key
        self.timeout = timeout

    def fixtures_for(self, day: date) -> list[Fixture]:
        payload = self._get("/fixtures", {"date": day.isoformat(), "timezone": "America/Fortaleza"})
        fixtures = [self._fixture_from_response(item) for item in payload.get("response", [])]
        return [fixture for fixture in fixtures if fixture is not None]

    def fixture_by_id(self, fixture_id: str) -> Fixture | None:
        if not fixture_id.startswith("api-football:"):
            return None
        raw_id = fixture_id.removeprefix("api-football:")
        payload = self._get("/fixtures", {"id": raw_id, "timezone": "America/Fortaleza"})
        response = payload.get("response", [])
        if not response:
            return None
        return self._fixture_from_response(response[0])

    def _get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(
                f"{self.base_url}{path}",
                params=params,
                headers={"x-apisports-key": self.api_key},
            )
            response.raise_for_status()
            return response.json()

    def _fixture_from_response(self, item: dict[str, Any]) -> Fixture | None:
        fixture = item.get("fixture") or {}
        teams = item.get("teams") or {}
        league = item.get("league") or {}
        fixture_id = fixture.get("id")
        date_text = fixture.get("date")
        home = (teams.get("home") or {}).get("name")
        away = (teams.get("away") or {}).get("name")
        if not fixture_id or not date_text or not home or not away:
            return None
        kickoff = datetime.fromisoformat(date_text.replace("Z", "+00:00")).astimezone(timezone.utc)
        home_stats = self._stats_from_fixture(item, side="home")
        away_stats = self._stats_from_fixture(item, side="away")
        home_xg = _estimate_xg(home_stats, away_stats, home_advantage=0.18)
        away_xg = _estimate_xg(away_stats, home_stats, home_advantage=-0.04)
        return Fixture(
            id=f"api-football:{fixture_id}",
            provider="api-football",
            provider_fixture_id=int(fixture_id),
            date=kickoff.date().isoformat(),
            league=league.get("name") or "Competicao",
            kickoff=kickoff.strftime("%H:%M"),
            home_team=home,
            away_team=away,
            home_xg=round(home_xg, 2),
            away_xg=round(away_xg, 2),
            source="API-Football",
            data_quality="real-provider",
            home_stats=home_stats,
            away_stats=away_stats,
        )

    @staticmethod
    def _stats_from_fixture(item: dict[str, Any], side: str) -> TeamStats:
        goals = ((item.get("goals") or {}).get(side)) or 0
        team = ((item.get("teams") or {}).get(side)) or {}
        winner = team.get("winner")
        form = 0.64 if winner is True else 0.38 if winner is False else 0.5
        return TeamStats(
            goals_for_avg=max(0.75, float(goals) + 1.05),
            goals_against_avg=1.2,
            form_score=form,
            shots_avg=11.0 + float(goals),
            corners_avg=4.8,
            cards_avg=2.2,
        )


def provider() -> FootballDataProvider:
    api_key = os.getenv("API_FOOTBALL_KEY") or os.getenv("APISPORTS_KEY")
    if api_key:
        return ApiFootballProvider(api_key)
    return DemoProvider()


def fixtures_for(day: date) -> list[Fixture]:
    try:
        fixtures = provider().fixtures_for(day)
    except (httpx.HTTPError, ValueError):
        fixtures = []
    return fixtures or DemoProvider().fixtures_for(day)


def fixture_by_id(fixture_id: str) -> Fixture | None:
    selected = provider().fixture_by_id(fixture_id)
    if selected is not None:
        return selected
    return DemoProvider().fixture_by_id(fixture_id)


def parse_day(value: str | None) -> date:
    if not value:
        return date.today()
    return datetime.strptime(value, "%Y-%m-%d").date()


def available_dates(days: int = 10) -> list[str]:
    start = date.today() - timedelta(days=2)
    return [(start + timedelta(days=offset)).isoformat() for offset in range(days)]


def _estimate_xg(own: TeamStats, opponent: TeamStats, home_advantage: float) -> float:
    attack = own.goals_for_avg * 0.52 + own.shots_avg * 0.045 + own.corners_avg * 0.035
    defense = opponent.goals_against_avg * 0.30
    form = (own.form_score - 0.5) * 0.45
    return max(0.35, min(3.8, attack + defense + form + home_advantage))
