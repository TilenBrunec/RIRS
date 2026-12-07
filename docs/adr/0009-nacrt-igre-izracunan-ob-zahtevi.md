---
status: accepted
date: 2026-12-07
decision-makers: Tilen Brunec
---

# Načrt igre po fazah se izračuna ob zahtevi in ne shrani v bazo

## Kontekst in problem

US-08 zahteva načrt igre za linijsko fazo, sredino in pozno igro. Vsi vhodni podatki (matchup,
profil nasprotne sestave, udeleženci) so že shranjeni v `live_analyses`. Ali naj delavec načrt
izračuna in shrani v nov stolpec, ali naj ga API izračuna ob vsaki zahtevi?

## Dejavniki odločitve

- Migracije so zaščiten del projekta (AGENTS.md) in podaljšajo deploy na Render.
- Izračun je deterministična pravila nad že shranjenimi podatki in eno poizvedbo šampionov.
- US-15 želi, da je odprta analiza enaka kot ob nastanku.

## Obravnavane možnosti

- Nov JSONB stolpec `live_analyses.plan`, izračun v delavcu (kot `matchup`).
- Izračun ob zahtevi `GET /analyses/{id}/plan`.

## Odločitev

Izbrana možnost: "izračun ob zahtevi", ker ne potrebuje migracije, ne podaljša analize v delavcu
in se izboljšave pravil takoj odrazijo tudi v starejših analizah.

### Posledice

- Dobro, ker ni spremembe sheme in je funkcionalnost neodvisna od poteka analize.
- Dobro, ker frontend načrt naloži šele, ko je analiza končana (manjši SSE dogodki).
- Slabo, ker se načrt stare analize lahko spremeni po uvozu novega patcha (odstopanje od US-15).

### Potrditev

Test `tests/db/test_analyses_api.py::test_nacrt_igre_koncane_analize` in pregled, da v
`alembic/versions/` ni nove migracije.

## Dodatne informacije

Če bo US-15 zahteval natančno ponovljivost, se načrt shrani ob koncu analize v delavcu
(`app/analysis/pipeline.py`) z isto funkcijo `build_game_plan`. Povezano: ADR-0004, ADR-0006.
