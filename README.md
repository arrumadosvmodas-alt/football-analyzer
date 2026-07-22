# Football Analyzer

MVP para análise determinística de mercados de futebol. O motor calcula probabilidades e EV; modelos de linguagem, quando adicionados, servem somente para narrativa.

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

## Segurança

Copie `.env.example` para `.env` apenas localmente. Nunca versione chaves. A service role do Supabase deve existir somente na API.

## Estado do MVP

- Dashboard demonstrativo e responsivo
- Health check e endpoint determinístico de análise
- Poisson para gols, probabilidades 1X2, over/under e ambas marcam
- Cálculo e ranking de EV
- Migration inicial com RLS
- Testes do motor e CI

Os dados demonstrativos não representam recomendação de aposta. Um provedor licenciado e backtesting temporal são obrigatórios antes de uso real.
