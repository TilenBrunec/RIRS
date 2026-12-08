# 002 – Prilagoditev ravni razlage – tehnični načrt

## Pregled

Raven se hrani v obstoječem stolpcu `users.explanation_level` (enum `beginner`, `intermediate`,
`advanced`, privzeto `intermediate`; dodan že v prvi migraciji). Prilagoditev priporočila je čista
funkcija na backendu, ki jo uporablja končna točka priporočila; frontend jo pokliče z ravnjo
prijavljenega uporabnika. Pravila builda označijo situacijske predmete, da lahko napredna raven
izpiše pogoj.

## Viri podatkov

| Podatek | Vir |
|---|---|
| Raven uporabnika | `users.explanation_level` (brez migracije) |
| Priporočilo | `live_analyses.recommendation` oz. `recommend_build` ob preklopu stanja igre |
| Situacijski predmet | nov ključ `situational` v predmetu iz `app/recommend/rules.py` (`healing`, `tank`, `cc`, `poke`, `burst`, `physical`, `magic`) |

## Backend

- `app/recommend/explanation.py` (čiste funkcije):
  - `strip_numbers(text)` – odstrani oklepaje s številkami, odstotke in »vpliv na oceno«.
  - `adapt_recommendation(rec, level)` → kopija priporočila z dodanim `explanation_level`:
    beginner = prva varianta, razlogi brez številk, brez `pick_rate`, `win_rate`, `start_items`
    statistike, `typical_minute`, `score`; intermediate = nespremenjeno; advanced = vse in
    `condition` pri predmetih z `situational`.
  - `CONDITIONS` – besedilo pogoja po ključu situacije.
- `app/recommend/rules.py`: `_item_out` doda `situational`, ko razlog izhaja iz grožnje ali obrambe.
- `app/api/routes/auth.py`: `UserOut` dobi `explanation_level`; `PATCH /auth/me` z
  `{"explanation_level": ...}` (Pydantic enum → 422; `CurrentUser` → 401).
- `app/api/routes/analyses.py`: `GET /analyses/{id}/recommendation?state=&level=` – `level`
  neobvezen, privzeto `intermediate`.

## Frontend

- `lib/api.ts`, `lib/auth.tsx`: metoda `PATCH`, `User.explanation_level`, `updateUser`.
- `lib/explanation.ts`: tip `ExplanationLevel`, oznake in opisi ravni, `levelOf(user)`.
- `lib/analysis.ts`: `fetchRecommendation(id, state, level)`, `BuildItem.condition`.
- `components/profile/explanation-level.tsx`: izbira ravni (radio skupina) na `/profil`.
- `build-panel.tsx`: ob ravni ≠ srednji naloži prilagojeno priporočilo; oznaka ravni s povezavo
  na `/profil`; prikaz `condition` pri predmetu.

## Odločitve

| Odločitev | Utemeljitev |
|---|---|
| Prilagoditev na backendu, ne v brskalniku | Ena implementacija za frontend in MCP strežnik; testirana s pytest. |
| Raven kot parameter `level`, ne iz žetona | SSE in `GET /analyses/{id}` sta dostopna brez prijave (gost); parameter ohrani javni API enostaven. |
| Brez migracije | Stolpec `explanation_level` že obstaja. |
| `PATCH /auth/me` | Nastavitev pripada prijavljenemu uporabniku; obstoječi router in `UserOut`. |

## Testi

- `tests/test_explanation.py`: začetnik (ena varianta, brez številk, brez statistik), srednji
  (nespremenjeno), napreden (pogoj), `strip_numbers`.
- `tests/test_rules_recommender.py`: predmet proti zdravljenju ima `situational = "healing"`.
- `tests/db/test_auth_api.py`: privzeta raven, sprememba, 422, 401.
- `tests/db/test_analyses_api.py`: `?level=beginner` vrne eno varianto.
- Frontend `lib/explanation.test.ts`, `lib/analysis.test.ts` (URL z `level`).

## Tveganja

- `strip_numbers` je regex nad slovenskim besedilom; novi razlogi z drugačno obliko številk bi
  lahko ostali s številkami – test pokrije vse obstoječe predloge razlogov.
