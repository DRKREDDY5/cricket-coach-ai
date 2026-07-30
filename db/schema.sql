-- Cricket Coach — Supabase schema
-- Run this in Supabase → SQL Editor → New query → paste → Run

-- ── Player profiles (one row per authenticated user) ──────────────────────
create table if not exists profiles (
  id           uuid primary key references auth.users(id) on delete cascade,
  display_name text,
  role         text default 'all-rounder',   -- batsman / bowler / all-rounder / wicket-keeper
  age_group    text default 'teen',
  equipment    text default 'minimal',       -- none / minimal / full
  has_partner  boolean default false,
  has_space    boolean default true,
  goal         text,
  created_at   timestamptz default now(),
  updated_at   timestamptz default now()
);

-- ── Per-skill level progress ──────────────────────────────────────────────
-- Tracks which level the player has reached in each skill.
create table if not exists skill_progress (
  id           bigserial primary key,
  user_id      uuid references auth.users(id) on delete cascade,
  skill        text not null,                -- batting / bowling / fielding / keeping / fitness
  level        int  not null default 1,      -- 1..4
  unlocked     boolean default false,        -- has the player cleared this level?
  cleared_at   timestamptz,
  unique (user_id, skill, level)
);

-- ── Challenge completions ─────────────────────────────────────────────────
-- Each level has challenges; this logs which ones a player has completed.
create table if not exists challenge_log (
  id            bigserial primary key,
  user_id       uuid references auth.users(id) on delete cascade,
  skill         text not null,
  level         int  not null,
  challenge_key text not null,               -- stable id for the challenge
  passed        boolean default false,
  attempts      int default 1,
  note          text,
  completed_at  timestamptz default now(),
  unique (user_id, skill, level, challenge_key)
);

-- ── Practice sessions (the memory that feeds the agent) ───────────────────
create table if not exists practice_log (
  id         bigserial primary key,
  user_id    uuid references auth.users(id) on delete cascade,
  skill      text,
  focus      text,
  note       text,
  logged_at  timestamptz default now()
);

-- ── Row Level Security: users can only see/edit their own rows ────────────
alter table profiles        enable row level security;
alter table skill_progress  enable row level security;
alter table challenge_log   enable row level security;
alter table practice_log    enable row level security;

create policy "own profile"    on profiles
  for all using (auth.uid() = id) with check (auth.uid() = id);

create policy "own progress"   on skill_progress
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

create policy "own challenges" on challenge_log
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

create policy "own practice"   on practice_log
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ── Auto-create a profile row when a user signs up ────────────────────────
create or replace function handle_new_user()
returns trigger language plpgsql security definer as $$
begin
  insert into public.profiles (id, display_name)
  values (new.id, coalesce(new.raw_user_meta_data->>'display_name', split_part(new.email,'@',1)));
  return new;
end; $$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function handle_new_user();
