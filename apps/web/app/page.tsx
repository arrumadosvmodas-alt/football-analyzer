"use client";

import {FormEvent, useEffect, useMemo, useState} from "react";

type Fixture = {
  id: string;
  provider: string;
  date: string;
  league: string;
  kickoff: string;
  home_team: string;
  away_team: string;
  home_xg: number;
  away_xg: number;
  source: string;
  data_quality: string;
};

type Scenario = {
  market: string;
  selection: string;
  probability: number;
  confidence: number;
  insight: string;
};

type Learning = {
  status: string;
  sample_size: number;
  calibration_factor: number;
};

const today = new Date().toISOString().slice(0, 10);
const api = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const confidenceLabel = (score: number) => {
  if (score >= 0.78) return "Alta";
  if (score >= 0.62) return "Media";
  return "Baixa";
};

const sourceLabel = (quality: string) => quality === "real-provider" ? "Dados reais" : "Fallback demo";

export default function Home() {
  const [selectedDate, setSelectedDate] = useState(today);
  const [fixtures, setFixtures] = useState<Fixture[]>([]);
  const [selectedFixtureId, setSelectedFixtureId] = useState("");
  const [activeFixture, setActiveFixture] = useState<Fixture | null>(null);
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [dataSource, setDataSource] = useState("Carregando");
  const [dataQuality, setDataQuality] = useState("loading");
  const [learning, setLearning] = useState<Learning | null>(null);
  const [loadingFixtures, setLoadingFixtures] = useState(false);
  const [loadingAnalysis, setLoadingAnalysis] = useState(false);
  const [error, setError] = useState("");
  const [count, setCount] = useState(0);

  const averageProbability = useMemo(
    () => scenarios.length ? scenarios.reduce((sum, item) => sum + item.probability, 0) / scenarios.length : 0,
    [scenarios],
  );
  const best = scenarios[0];

  useEffect(() => {
    let ignore = false;
    async function loadFixtures() {
      setLoadingFixtures(true);
      setError("");
      try {
        const response = await fetch(`${api}/fixtures?date=${selectedDate}`);
        if (!response.ok) throw new Error(`A API respondeu com status ${response.status}.`);
        const data = await response.json();
        if (ignore) return;
        setFixtures(data.fixtures);
        setDataSource(data.source || "Indisponivel");
        setDataQuality(data.data_quality || "empty");
        setSelectedFixtureId(data.fixtures[0]?.id || "");
        setActiveFixture(null);
        setScenarios([]);
        setLearning(null);
      } catch (err) {
        if (!ignore) setError(err instanceof Error ? err.message : "Nao foi possivel carregar as partidas.");
      } finally {
        if (!ignore) setLoadingFixtures(false);
      }
    }
    loadFixtures();
    return () => { ignore = true; };
  }, [selectedDate]);

  async function analyze(event: FormEvent) {
    event.preventDefault();
    if (!selectedFixtureId) return;
    setLoadingAnalysis(true);
    setError("");
    try {
      const response = await fetch(`${api}/analyses/fixture`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({fixture_id: selectedFixtureId}),
      });
      if (!response.ok) throw new Error(`A API respondeu com status ${response.status}.`);
      const data = await response.json();
      setActiveFixture(data.fixture);
      setScenarios(data.scenarios);
      setDataSource(data.data_source || data.fixture.source);
      setDataQuality(data.data_quality || data.fixture.data_quality);
      setLearning(data.learning || null);
      setCount((value) => value + 1);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Nao foi possivel executar a analise.");
    } finally {
      setLoadingAnalysis(false);
    }
  }

  const selectedFixture = fixtures.find((fixture) => fixture.id === selectedFixtureId) || null;
  const displayFixture = activeFixture || selectedFixture;

  return <main>
    <header>
      <div>
        <span className="eyebrow">Cenarios estatisticos com IA interna</span>
        <h1>Football Analyzer</h1>
        <p>Selecione uma data, escolha a partida e veja mercados provaveis calculados a partir dos dados coletados.</p>
      </div>
    </header>

    <section className="controlPanel">
      <form onSubmit={analyze}>
        <label>Data da rodada
          <input type="date" value={selectedDate} onChange={(event) => setSelectedDate(event.target.value)} />
        </label>
        <label>Partida
          <select value={selectedFixtureId} onChange={(event) => setSelectedFixtureId(event.target.value)} disabled={loadingFixtures || fixtures.length === 0}>
            {fixtures.map((fixture) => <option key={fixture.id} value={fixture.id}>{fixture.kickoff} - {fixture.home_team} vs {fixture.away_team}</option>)}
          </select>
        </label>
        <button disabled={loadingFixtures || loadingAnalysis || !selectedFixtureId}>{loadingAnalysis ? "Calculando..." : "Analisar cenarios"}</button>
      </form>
      {error && <p className="error">{error}</p>}
    </section>

    <section className="stats">
      <article><span>Partidas na data</span><strong>{loadingFixtures ? "..." : fixtures.length}</strong></article>
      <article><span>Fonte</span><strong>{sourceLabel(dataQuality)}</strong><small>{dataSource}</small></article>
      <article><span>Cenario principal</span><strong className="positive">{best ? `${(best.probability * 100).toFixed(1)}%` : "-"}</strong></article>
      <article><span>Aprendizado</span><strong>{learning ? learning.sample_size : 0}</strong><small>amostras calibradas</small></article>
    </section>

    <section className="panel">
      <div className="panelTitle">
        <div>
          <span className="live">{displayFixture?.league || "RODADA"}</span>
          <h2>{displayFixture ? <>{displayFixture.home_team} <small>vs</small> {displayFixture.away_team}</> : "Escolha uma partida"}</h2>
        </div>
        {displayFixture && <p>{displayFixture.date} - {displayFixture.kickoff} - xG {displayFixture.home_xg.toFixed(2)} x {displayFixture.away_xg.toFixed(2)}</p>}
      </div>

      {scenarios.length ? <div className="table">
        <div className="row head"><span>Cenario provavel</span><span>Probabilidade</span><span>Confianca</span><span>Base estatistica</span></div>
        {scenarios.map((item, index) => <div className="row" key={item.market}>
          <span><b>{index + 1}</b><em>{item.selection}</em></span>
          <span className="positive">{(item.probability * 100).toFixed(1)}%</span>
          <span><i>{confidenceLabel(item.confidence)}</i></span>
          <span><small>{item.insight}</small></span>
        </div>)}
      </div> : <div className="empty">
        <strong>Nenhuma analise executada</strong>
        <p>Escolha a data e a partida. O sistema avalia varios mercados e mostra apenas os cenarios mais provaveis.</p>
      </div>}
    </section>
    <footer>{dataQuality === "real-provider" ? "Dados coletados por provedor oficial configurado." : "Configure API_FOOTBALL_KEY no Railway para trocar o fallback por partidas reais."} Probabilidade nao garante ocorrencia.</footer>
  </main>;
}
