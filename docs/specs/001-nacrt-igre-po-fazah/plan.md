# 001 – Načrt igre po fazah – tehnični načrt

## Pregled

Načrt je pravilo-temelječ izračun iz podatkov, ki jih analiza že ima: matchup kartica (okna moči
proti linijskemu nasprotniku), profil nasprotne sestave (grožnje), šampioni obeh ekip (razredi in
ocene iz baze znanja) in moč šampionov v kratkih/dolgih tekmah iz zbranih tekem. Izračuna se ob
zahtevi `GET /analyses/{id}/plan` (ADR-0009), frontend ga prikaže v novem panelu.

## Viri podatkov

| Podatek | Vir |
|---|---|
| Okna moči v liniji, nasprotnik | `live_analyses.matchup` (`windows`, `opponent`) |
| Grožnje nasprotne sestave | `live_analyses.enemy_comp.threats` |
| Udeleženci, ekipe, Smite | `live_analyses.participants` (`team_id`, `spell1_id/spell2_id`, `is_target`) |
| Razredi in ocene šampionov | tabela `champions` (`classes`, `engage`, `cc`) |
| Skaliranje šampionov | `app.matchup.power.phase_strength` (win rate v kratkih in dolgih tekmah) |

## Backend

- Nov paket `app/plan/` z modulom `phases.py` (čiste funkcije, brez baze):
  - `team_window(allies, enemies, phases)` → `{"key": "early" | "even" | "late", "label", "reason"}`;
    skaliranje šampiona = utež razreda (strelec +1, čarovnik +0,5, tank +0,25, podpora 0,
    borec −0,25, morilec −0,75) + 4 × (late − early) iz `phase_strength`; razlika povprečij
    ekip ≥ 0,2 → "late", ≤ −0,2 → "early".
  - `wave_plan(matchup)` → točka o valu iz prvega okna do levela 6.
  - `jungle_warning(enemy_jungler)` → točka, če ima jungler `engage` ali `cc` ≥ 2.
  - `build_game_plan(...)` → `{"team_window": ..., "phases": [{"key", "label", "minutes", "points": [{"kind", "text", "reason"}]}]}`.
- `app/analysis/pipeline.py`: `build_game_plan_for(session, analysis)` prebere šampione vseh 10
  udeležencev in `phase_strength`, pokliče `build_game_plan`.
- `app/api/routes/analyses.py`: `GET /analyses/{analysis_id}/plan` – 404/409 kot pri
  `/recommendation` in `/matchup` (skill `nova-api-koncna-tocka`).
- Brez migracije in brez novih odvisnosti.

## Frontend

- `src/lib/analysis.ts`: tipi `GamePlan`, `GamePlanPhase`, `GamePlanPoint`, `TeamWindow`,
  klic `fetchGamePlan(analysisId)`, konstanta `POINT_KIND_LABEL` (val, objektiv, ...).
- `src/components/analysis/game-plan-panel.tsx` (skill `nov-panel-analize`): značka okna moči
  ekipe v glavi panela, trije stolpci (lg) s fazami, oštevilčene točke z oznako vrste in razlogom.
- `analysis-view.tsx`: panel pod `MatchupPanel`, samo pri `status === "completed"`.

## Odločitve

| Odločitev | Utemeljitev |
|---|---|
| Izračun ob zahtevi, brez stolpca v bazi | Brez migracije (zaščiten del), izračun je hiter (< 10 ms, 1 poizvedba šampionov + agregat tekem); ADR-0009. |
| Pravila namesto modela | Za načrt ni učnih podatkov (ADR-0006: pravila kot rezerva); razlage morajo biti berljive. |
| Uporaba shranjene matchup kartice | Načrt se ujema s tem, kar igralec vidi v matchup panelu ob nastanku analize. |
| Okno moči ekipe iz razredov + `phase_strength` | Razredi delujejo brez zbranih tekem (fixtures), zbrane tekme jih izboljšajo. |

## Testi

- Enotski `tests/test_game_plan.py`: trije deli z 2–3 točkami (AC-1), val ob zaostanku/prednosti/
  brez nasprotnika (AC-2), objektiv in okno ekipe zgodaj/pozno (AC-3), grožnja v pozni igri (AC-4),
  opozorilo junglerja (AC-5), prazna baza znanja (robni primer).
- API `tests/db/test_analyses_api.py`: 200 s tremi fazami, 409 za analizo brez tekme, 404 (AC-6).
- Frontend `src/lib/analysis.test.ts`: URL `fetchGamePlan` in oznake vrst točk (AC-7).

## Tveganja

- Hevristika skaliranja je groba; z več zbranimi tekmami jo izboljša `phase_strength`.
- Sprememba baze znanja (nov patch) lahko spremeni načrt stare analize – sprejemljivo (ADR-0009).
