const markets = [
  { name: "Mais de 2,5 gols", probability: 61.2, odd: 1.86, ev: 13.8, confidence: "Alta" },
  { name: "Ambas marcam", probability: 58.4, odd: 1.82, ev: 6.3, confidence: "Média" },
  { name: "Mandante ou empate", probability: 76.5, odd: 1.38, ev: 5.6, confidence: "Alta" },
];

export default function Home() {
  return <main>
    <header><div><span className="eyebrow">MVP • Poisson v1</span><h1>Football Analyzer</h1><p>Oportunidades explicáveis, números auditáveis.</p></div><button>Nova análise</button></header>
    <section className="stats"><article><span>Partidas hoje</span><strong>12</strong></article><article><span>Analisadas</span><strong>8</strong></article><article><span>EV médio</span><strong>+8,6%</strong></article></section>
    <section className="panel"><div className="panelTitle"><div><span className="live">PRÓXIMA PARTIDA</span><h2>Flamengo <small>vs</small> Palmeiras</h2></div><p>Brasileirão • 20:30</p></div>
      <div className="table"><div className="row head"><span>Mercado</span><span>Prob.</span><span>Odd</span><span>EV</span><span>Confiança</span></div>{markets.map((m, i) => <div className="row" key={m.name}><span><b>{i + 1}</b>{m.name}</span><span>{m.probability}%</span><span>{m.odd}</span><span className="positive">+{m.ev}%</span><span><i>{m.confidence}</i></span></div>)}</div>
    </section>
    <footer>Dados demonstrativos • Apostar envolve risco de perda.</footer>
  </main>;
}
