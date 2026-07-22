create table if not exists analysis_feedback (
  id uuid primary key default gen_random_uuid(),
  fixture_id text not null,
  provider text not null,
  market text not null,
  predicted_probability numeric(6,5) not null check (predicted_probability >= 0 and predicted_probability <= 1),
  predicted_confidence numeric(6,5) not null check (predicted_confidence >= 0 and predicted_confidence <= 1),
  occurred boolean,
  result_payload jsonb,
  created_at timestamptz not null default now(),
  settled_at timestamptz
);

create index if not exists analysis_feedback_fixture_idx on analysis_feedback (fixture_id);
create index if not exists analysis_feedback_market_idx on analysis_feedback (market);
create index if not exists analysis_feedback_settled_idx on analysis_feedback (settled_at) where settled_at is not null;
