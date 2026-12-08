# 002 – Prilagoditev ravni razlage – naloge

Oznaka `[x]` pomeni opravljeno in preverjeno z navedeno potrditvijo.

## Backend

- [x] **T1** `app/recommend/explanation.py`: `strip_numbers`, `adapt_recommendation`, `CONDITIONS`
  – AC-3, AC-4, AC-5 – potrditev: `uv run pytest tests/test_explanation.py`
- [x] **T2** `rules.py`: ključ `situational` pri predmetih – AC-5 – potrditev:
  `uv run pytest tests/test_rules_recommender.py`
- [x] **T3** `UserOut.explanation_level` in `PATCH /auth/me` – AC-1, AC-2 – potrditev:
  `uv run pytest tests/db/test_auth_api.py -k raven`
- [x] **T4** `GET /analyses/{id}/recommendation?level=` – AC-3, AC-6 – potrditev:
  `uv run pytest tests/db/test_analyses_api.py -k raven`

## Frontend

- [x] **T5** `PATCH` v `api.ts`, `explanation_level` in `updateUser` v `auth.tsx`,
  `lib/explanation.ts` s testi – AC-1 – potrditev: `npm run test`
- [x] **T6** Izbira ravni na `/profil` – AC-1 – potrditev: `npm run lint && npx tsc --noEmit`
- [x] **T7** `BuildPanel`: prilagojeno priporočilo, oznaka ravni, pogoj – AC-3–AC-7 –
  potrditev: `npm run lint && npx tsc --noEmit && npm run test`

## Zaključek

- [x] **T8** Lint in testi celotnega projekta (AGENTS.md, *Pravilo pred oddajo*).
- [x] **T9** README (US-13), `07-pregled-projekta.md`, PR.
