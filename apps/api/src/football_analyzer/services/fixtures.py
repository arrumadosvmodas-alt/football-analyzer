from datetime import date, datetime, timedelta
from pydantic import BaseModel


class Fixture(BaseModel):
    id: str
    date: str
    league: str
    kickoff: str
    home_team: str
    away_team: str
    home_xg: float
    away_xg: float


TEAMS = [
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

LEAGUES = ["Brasileirao", "Premier League", "Libertadores", "Copa do Brasil"]
KICKOFFS = ["16:00", "18:30", "20:30", "21:00"]


def fixtures_for(day: date) -> list[Fixture]:
    seed = day.toordinal()
    fixtures: list[Fixture] = []
    used: set[int] = set()
    for slot in range(6):
        home_index = (seed + slot * 3) % len(TEAMS)
        away_index = (seed + slot * 5 + 4) % len(TEAMS)
        while away_index == home_index or away_index in used:
            away_index = (away_index + 1) % len(TEAMS)
        used.add(home_index)
        used.add(away_index)
        home_name, home_power = TEAMS[home_index]
        away_name, away_power = TEAMS[away_index]
        tempo = ((seed + slot) % 5 - 2) * 0.07
        home_xg = round(max(0.55, home_power * 0.92 + 0.23 + tempo), 2)
        away_xg = round(max(0.45, away_power * 0.82 - tempo), 2)
        fixtures.append(
            Fixture(
                id=f"{day.isoformat()}-{slot + 1}",
                date=day.isoformat(),
                league=LEAGUES[(seed + slot) % len(LEAGUES)],
                kickoff=KICKOFFS[slot % len(KICKOFFS)],
                home_team=home_name,
                away_team=away_name,
                home_xg=home_xg,
                away_xg=away_xg,
            )
        )
    return fixtures


def parse_day(value: str | None) -> date:
    if not value:
        return date.today()
    return datetime.strptime(value, "%Y-%m-%d").date()


def fixture_by_id(fixture_id: str) -> Fixture | None:
    try:
        day_text = fixture_id.rsplit("-", 1)[0]
        day = parse_day(day_text)
    except ValueError:
        return None
    for fixture in fixtures_for(day):
        if fixture.id == fixture_id:
            return fixture
    return None


def available_dates(days: int = 10) -> list[str]:
    start = date.today() - timedelta(days=2)
    return [(start + timedelta(days=offset)).isoformat() for offset in range(days)]
