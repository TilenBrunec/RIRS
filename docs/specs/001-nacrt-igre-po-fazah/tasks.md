# 001 – Načrt igre po fazah – naloge

Oznaka `[x]` pomeni opravljeno in preverjeno z navedeno potrditvijo.

## Backend

- [ ] **T1** Paket `app/plan/` in `team_window` (skaliranje ekip iz razredov in `phase_strength`)
  – AC-3 – potrditev: `uv run pytest tests/test_game_plan.py -k okno`
- [ ] **T2** `wave_plan` – upravljanje vala iz oken matchupa do levela 6, z razlogom; brez
  nasprotnika izenačeno – AC-2 – potrditev: `uv run pytest tests/test_game_plan.py -k val`
- [ ] **T3** `jungle_warning` – nasprotni jungler s Smite in engage/CC ≥ 2 – AC-5 –
  potrditev: `uv run pytest tests/test_game_plan.py -k jungler`
- [ ] **T4** `build_game_plan` – trije deli z 2–3 točkami, objektiv v sredini, grožnja v pozni
  igri, robni primeri – AC-1, AC-3, AC-4 – potrditev: `uv run pytest tests/test_game_plan.py`
- [ ] **T5** `build_game_plan_for` v `pipeline.py` in route `GET /analyses/{id}/plan` (404, 409)
  – AC-6 – potrditev: `uv run pytest tests/db/test_analyses_api.py -k nacrt` (s `TEST_DATABASE_URL`)

## Frontend

- [ ] **T6** Tipi `GamePlan*`, `fetchGamePlan`, `POINT_KIND_LABEL`, `PHASE_ORDER` v
  `lib/analysis.ts` s testi – AC-7 – potrditev: `npm run test`
- [ ] **T7** `GamePlanPanel` in vključitev v `analysis-view.tsx` pod matchup kartico – AC-1, AC-7
  – potrditev: `npm run lint && npx tsc --noEmit`

## Zaključek

- [ ] **T8** Lint in testi celotnega projekta (AGENTS.md, *Pravilo pred oddajo*).
- [ ] **T9** ADR-0009, README (*Agentno programiranje*, US-08), `07-pregled-projekta.md`, PR.
