# Skladnost PR #8 – US-13: prilagoditev ravni razlage

Datum: 2026-12-29 · Commit: `34dcd4c` · Povezano: US-13, F13,
[`docs/specs/002-raven-razlage/`](../specs/002-raven-razlage/spec.md), ADR-0007, ADR-0009

Pregled je narejen s skillom `skladnost-s-specifikacijami` (`.claude/skills/`).

## Povzetek

PR doda izbiro ravni razlage na profilu (`PATCH /auth/me`), prilagoditev priporočila builda ob
zahtevi (`?level=`) in oznako ravni na strani analize. Vseh sedem sprejemnih kriterijev iz
`spec.md` je izvedenih in pokritih s testi. Odprto je eno vsebinsko vprašanje: odločitev ADR-0007
(2–3 variante builda zaradi pravil Riot) in raven *Začetnik* z eno varianto si nasprotujeta.
V dokumentaciji je še en neskladen stavek.

## Odstopanja

| # | Vrsta | Mesto v kodi | Zahteva / ADR | Opis | Predlagan popravek |
|---|---|---|---|---|---|
| 1 | Odstopanje (dokumentacija) | `docs/07-pregled-projekta.md:22` | F08, F13 (`docs/02-funkcionalnosti-in-obseg.md:60,65`) | Stavek »F08–F13 niso implementirani« velja še iz MVP, nekaj vrstic nižje (`:24–28`) pa piše, da sta F08 in F13 implementirana. | Stavek spremeni v »F09–F12 niso implementirani; F08 in F13 sta dodana kot nadgradnja (spodaj).« |
| 2 | Manjka (test) | `backend/tests/db/test_auth_api.py:163` | AC-1 (»velja tudi po ponovni prijavi«) | Test preveri `GET /auth/me` z istim žetonom po `PATCH`, ne pa nove prijave. V PR #8 tega ni pokrival noben test. | Dodaj API test: `PATCH` → `POST /auth/login` → `GET /auth/me` vrne izbrano raven. *(Po PR #15 je delno pokrito z `e2e/tests/raven-razlage.spec.ts`, ki preveri raven po osvežitvi strani.)* |

## Ne morem presoditi

- **ADR-0007 proti AC-3.** ADR-0007 (`docs/adr/0007-vec-variant-builda.md:28`) izbere 2–3
  variante, ker »je skladna s pravili Riot« in »ohranja odločitev pri igralcu« (pravila Riot
  zahtevajo raznolikost buildov in ne smejo narekovati odločitev). Raven *Začetnik* v
  `backend/app/recommend/explanation.py:93–94` vrne samo prvo varianto (`variants[:1]`), kar
  zahtevata AC-3 in F13 (`docs/02-funkcionalnosti-in-obseg.md:65`). Spec 002 ADR-0007 ne omenja.
  Iz dokumentacije ni jasno, ali pravila Riot dopuščajo eno varianto, če jo igralec izbere sam.
  **Predlog:** nov ADR (ali dopolnitev ADR-0007) z odločitvijo, da je ena varianta dovoljena kot
  izbira igralca, ki jo lahko spremeni. Na panelu builda na ravni *Začetnik* dodaj še besedilo
  »Na voljo sta še 2 varianti – spremeni raven« (zdaj je samo povezava »Spremeni raven«,
  `frontend/src/components/analysis/build-panel.tsx:259`).
- **Podatkovni model.** `docs/03-podatkovni-model.md:9` navede stolpec `explanation_level`,
  ne pa dovoljenih vrednosti (`beginner`, `intermediate`, `advanced`) in privzete vrednosti.
  Ni jasno, ali dokument namenoma ne navaja vrednosti enumov. **Predlog:** dodaj vrednosti v opis
  tabele `users`.

## Skladno

- AC-1: izbira na `/profil` (`frontend/src/components/profile/explanation-level.tsx`), privzeto
  *Srednji* (`test_raven_razlage_je_privzeto_srednja`).
- AC-2: 422 za neznano raven in 401 brez prijave
  (`test_neznana_raven_razlage_je_zavrnjena`, `test_raven_razlage_lahko_spremeni_samo_prijavljen_uporabnik`,
  `test_neznana_raven_pri_priporocilu_je_zavrnjena`).
- AC-3: ena varianta brez številk in statistik (`backend/tests/test_explanation.py:63–102`,
  `test_raven_zacetnik_vrne_eno_varianto_brez_stevilk`).
- AC-4: srednja raven ne spremeni priporočila (`test_srednja_raven_ne_spremeni_priporocila`).
- AC-5: pogoj pri situacijskih predmetih (`test_napreden_vidi_pogoj_pri_situacijskem_predmetu`,
  `test_vsak_situacijski_kljuc_pravil_ima_pogoj`).
- AC-6: raven velja ob preklopu stanja igre (`build-panel.tsx:230`,
  `backend/tests/db/test_analyses_api.py:240`, `frontend/src/lib/analysis.test.ts:75`).
- AC-7: oznaka ravni s povezavo na `/profil` (`build-panel.tsx:259`).
- ADR-0009: prilagoditev se izračuna ob zahtevi, brez nove migracije (raven je v obstoječem
  stolpcu `users.explanation_level`).
- AGENTS.md: logika v čisti funkciji (`app/recommend/explanation.py`), routa samo kliče
  `adapt_recommendation`; napake API so slovenske; imena testov so slovenski stavki.
