# Football Analyzer

MVP para analise estatistica de partidas de futebol. O sistema busca partidas por data, coleta dados de um provedor oficial quando configurado e gera cenarios provaveis com probabilidades e confianca.

## Desenvolvimento

Requisitos: Node 20+, pnpm 11+ e Python 3.11 ou 3.12.

```bash
pnpm install
python -m venv .venv
.venv/Scripts/python -m pip install -e "apps/api[dev]"
pnpm dev
```

API isolada:

```bash
.venv/Scripts/python -m uvicorn football_analyzer.main:app --app-dir apps/api/src --reload
```

## Dados reais

Para usar partidas reais, configure no Railway a variavel de ambiente:

```text
API_FOOTBALL_KEY=sua_chave_api_football
```

Sem essa chave, a API usa um fallback demonstrativo para manter o app funcionando. SofaScore e outros sites sem API publica nao devem ser raspados diretamente; use provedores oficiais/licenciados.

## IA interna e aprendizado

A camada `ScenarioIntelligence` combina xG estimado, forma, volume ofensivo, escanteios e cartoes para calibrar os cenarios. A migration `002_analysis_feedback.sql` cria a base para armazenar previsoes e resultados, permitindo calibracao futura com historico real.

## Estado do MVP

- Frontend com selecao de data e partida
- Backend com provider API-Football e fallback demonstrativo
- Motor Poisson para gols e cenarios de mercado
- IA interna inicial para calibrar probabilidades por contexto estatistico
- Estrutura Supabase para feedback e aprendizado
- Testes de API, motor e CI

Probabilidades nao garantem ocorrencia. Backtesting temporal e dados licenciados sao obrigatorios antes de uso comercial.
