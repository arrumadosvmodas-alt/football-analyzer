create extension if not exists pgcrypto;

create table public.competitions (id uuid primary key default gen_random_uuid(), name text not null, country text not null, season text not null, created_at timestamptz not null default now());
create table public.teams (id uuid primary key default gen_random_uuid(), name text not null, short_name text not null, country text not null, created_at timestamptz not null default now());
create table public.fixtures (id uuid primary key default gen_random_uuid(), competition_id uuid not null references public.competitions, home_team_id uuid not null references public.teams, away_team_id uuid not null references public.teams, kickoff timestamptz not null, status text not null default 'scheduled' check(status in ('scheduled','live','finished','postponed','cancelled')), created_at timestamptz not null default now());
create table public.odds_snapshots (id uuid primary key default gen_random_uuid(), fixture_id uuid not null references public.fixtures on delete cascade, provider text not null, market_type text not null, selection text not null, line numeric, decimal_odd numeric not null check(decimal_odd > 1), captured_at timestamptz not null, created_at timestamptz not null default now());
create table public.analyses (id uuid primary key default gen_random_uuid(), fixture_id uuid not null references public.fixtures on delete cascade, user_id uuid not null references auth.users on delete cascade, model_version text not null, status text not null check(status in ('pending','running','completed','failed')), created_at timestamptz not null default now());
create table public.analysis_items (id uuid primary key default gen_random_uuid(), analysis_id uuid not null references public.analyses on delete cascade, rank smallint not null check(rank between 1 and 8), market_type text not null, selection text not null, probability numeric not null check(probability between 0 and 1), decimal_odd numeric not null, ev numeric not null, created_at timestamptz not null default now(), unique(analysis_id, rank));

create index fixtures_kickoff_idx on public.fixtures(kickoff);
create index odds_fixture_captured_idx on public.odds_snapshots(fixture_id, captured_at desc);
create index analyses_fixture_idx on public.analyses(fixture_id);

alter table public.competitions enable row level security;
alter table public.teams enable row level security;
alter table public.fixtures enable row level security;
alter table public.odds_snapshots enable row level security;
alter table public.analyses enable row level security;
alter table public.analysis_items enable row level security;

create policy "authenticated reads competitions" on public.competitions for select to authenticated using (true);
create policy "authenticated reads teams" on public.teams for select to authenticated using (true);
create policy "authenticated reads fixtures" on public.fixtures for select to authenticated using (true);
create policy "authenticated reads odds" on public.odds_snapshots for select to authenticated using (true);
create policy "users read own analyses" on public.analyses for select to authenticated using (auth.uid() = user_id);
create policy "users create own analyses" on public.analyses for insert to authenticated with check (auth.uid() = user_id);
create policy "users read own analysis items" on public.analysis_items for select to authenticated using (exists(select 1 from public.analyses a where a.id = analysis_id and a.user_id = auth.uid()));
