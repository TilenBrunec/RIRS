---
name: skladnost-s-specifikacijami
description: Uporabi po združitvi pull requesta v main ali ko uporabnik reče "preveri skladnost PR #N". Spremembe iz PR primerja s specifikacijami (docs/specs, uporabniške zgodbe, podatkovni model) in ADR-ji ter pripravi kratek povzetek odstopanj z mestom v kodi, zahtevo ali ADR in predlaganim popravkom.
---

# Preverjanje skladnosti s specifikacijami in ADR-ji

Vhod: številka združenega PR (`#N`) ali commit združitve. Izhod: poročilo v
`docs/pregledi/skladnost-pr-N.md` in povzetek v odgovoru. Kode ne popravljaj, samo poročaj.

## 1. Zberi spremembe

```bash
gh pr view N --json title,body,mergeCommit,files,closingIssuesReferences
gh pr diff N                       # ali: git show <merge-commit> --stat in git diff <base>..<merge>
```

Zapiši seznam spremenjenih datotek po delih: backend (`app/<domena>/`, `app/api/routes/`,
`app/models/`, `alembic/versions/`), frontend (`src/app`, `src/components`, `src/lib`),
`mcp-server/`, CI (`.github/workflows/`), dokumentacija.

## 2. Poišči ustrezne zahteve

| Sprememba v ... | Primerjaj z |
|---|---|
| novo ali spremenjeno vedenje | `docs/05-uporabniske-zgodbe.md` (US-xx, sprejemni kriteriji) in `docs/specs/NNN-*/spec.md` (AC-x) |
| `docs/specs/NNN-*/tasks.md` | ali so vse naloge `[x]` res izvedene v diffu |
| `app/models/`, JSONB polja, migracije | `docs/03-podatkovni-model.md`, ADR-0005 |
| nova knjižnica, storitev, način izračuna | `docs/04-arhitektura-in-tehnoloski-sklad.md`, `docs/adr/*.md` |
| klic Riot API | ADR-0001 (samo `app/riot/` kliče Riot API) |
| delo v ozadju, napredek | ADR-0004 (Celery), ADR-0008 (SSE) |
| build in priporočila | ADR-0006 (LightGBM + pravila), ADR-0007 (več variant) |
| obseg, vloge | `docs/02-funkcionalnosti-in-obseg.md` (izven obsega) |
| konvencije | `AGENTS.md` (logika v čistih funkcijah, slovenske napake, testi, prepovedane datoteke) |

PR iz opisa ali imena veje poveži z US-xx ali spec. Če povezave ni, to zapiši kot ugotovitev.

## 3. Preveri

Za vsako zahtevo, ki se je sprememba dotika:

1. **Sprejemni kriteriji** – ali obstaja koda in test (`backend/tests/`, `frontend/src/**/*.test.ts`,
   `e2e/tests/`) za vsak AC. Manjkajoč test je odstopanje.
2. **ADR** – ali sprememba spoštuje odločitev (npr. nov stolpec kljub ADR-0009, klic Riot API
   izven `app/riot/`, sinhrono delo v routi namesto v delavcu).
3. **Podatkovni model** – ali se imena in oblike polj ujemajo z dokumentacijo.
4. **Obseg** – ali PR dodaja nekaj, kar je izven obsega.
5. **Dokumentacija** – ali je bila posodobljena, kjer se je vedenje spremenilo (spec, README,
   `docs/07-pregled-projekta.md`, `mcp-server/` ob spremembi API).

Vsako trditev podpri z mestom: `pot/do/datoteke.py:vrstica` in citatom zahteve (AC-x, US-xx,
ADR-NNNN). Brez dokaza ne trdi, da je nekaj narobe.

## 4. Oceni

- **Odstopanje** – koda je v nasprotju z zahtevo ali ADR.
- **Manjka** – zahteva iz spec/AC ni izvedena ali ni testirana.
- **Ne morem presoditi** – dokumentacija je nejasna, manjkajoča ali si nasprotuje. Navedi,
  katero vprašanje je treba razjasniti in kje naj se zapiše odgovor.
- **Skladno** – samo kratko, brez naštevanja vsake datoteke.

## 5. Poročilo

Ustvari `docs/pregledi/skladnost-pr-N.md`:

```markdown
# Skladnost PR #N – <naslov>

Datum: YYYY-MM-DD · Commit: <sha> · Povezano: US-xx, docs/specs/NNN-*, ADR-NNNN

## Povzetek
2–4 stavki: kaj PR spremeni in ali je skladen.

## Odstopanja
| # | Vrsta | Mesto v kodi | Zahteva / ADR | Opis | Predlagan popravek |
|---|---|---|---|---|---|

## Ne morem presoditi
- vprašanje, manjkajoč dokument, predlog, kam zapisati odločitev

## Skladno
- kratek seznam preverjenih zahtev
```

Če odstopanj ni, tabelo pusti z vrstico »Ni odstopanj.«

## 6. Issue (samo z dovoljenjem)

Za vsako **Odstopanje** ali **Manjka** predlagaj issue. Ustvari ga samo, ko uporabnik potrdi:

```bash
gh issue create --title "Skladnost PR #N: <kratek opis>" --label documentation \
  --body-file <datoteka z opisom: mesto v kodi, zahteva, predlagan popravek>
```

## Pogoste napake

- Primerjanje z neobstoječim dokumentom: najprej `ls docs/specs docs/adr`.
- Ugotovitev brez vrstice v kodi ali brez citata zahteve.
- Popravljanje kode med pregledom – skill samo poroča.
- Spregledani testi E2E (`e2e/tests/`) pri preverjanju sprejemnih kriterijev.
