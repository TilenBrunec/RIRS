# AGENTS.md – navodila za kodirnega agenta

RIFT_HELP je taktični pomočnik za League of Legends: iz aktivne tekme (Riot API) sestavi profil
nasprotne sestave, build, matchup kartico, profil sloga in načrt igre. Jezik projekta (UI,
dokumentacija, commiti, imena testov) je **slovenščina**; imena v kodi so angleška.

## Struktura

```
backend/            FastAPI (Python 3.12, uv)
  app/api/routes/   končne točke (analyses, auth, riot_accounts, admin, health)
  app/analysis/     potek analize: zajem → profiliranje → priporočila (pipeline.py)
  app/matchup/      matchup kartica, časovnica moči, vloge
  app/plan/         načrt igre po fazah (US-08)
  app/recommend/    build: pravila (rules.py) in model LightGBM (model.py)
  app/profiling/    profil igralnega sloga (US-06)
  app/riot/         EDINI modul, ki kliče Riot API (+ fixtures/ za način brez ključa)
  app/models/       SQLAlchemy modeli; alembic/versions/ so migracije
  tests/            pytest; tests/db/ potrebuje TEST_DATABASE_URL
frontend/           Next.js 16, React 19, TypeScript, Tailwind 4
  src/app/          strani (App Router, slovenske poti: /analiza/[id], /profil ...)
  src/components/   komponente; analysis/ = paneli strani analize, ui/ = Panel, Button, Field
  src/lib/          tipi in klici API (analysis.ts, api.ts), testi *.test.ts (Vitest)
mcp-server/         lasten MCP strežnik (Python, uradni SDK `mcp`), kliče REST API backenda
e2e/                E2E testi (Playwright) glavnih uporabniških tokov
docs/               zasnova, uporabniške zgodbe, ADR, specifikacije
design/             HTML koncepti zaslonov (vizualni slog)
.claude/skills/     ponovljivi postopki za agenta
```

## Dokumentacija – kdaj jo prebrati

| Datoteka | Preberi, ko ... |
|---|---|
| `docs/05-uporabniske-zgodbe.md` | začneš novo funkcionalnost (US-xx in sprejemni kriteriji) |
| `docs/02-funkcionalnosti-in-obseg.md` | preverjaš vloge, obseg in kaj je izven obsega |
| `docs/03-podatkovni-model.md` | spreminjaš modele ali JSONB strukture analize |
| `docs/04-arhitektura-in-tehnoloski-sklad.md` | dodajaš knjižnico ali novo komponento sistema |
| `docs/adr/` | sprejemaš arhitekturno odločitev (glej skill `pisanje-adr`) |
| `docs/specs/NNN-*/` | delaš po specifikacijskem toku (spec → plan → tasks) |
| `docs/05-wireframes.md`, `design/*.html` | delaš UI (barve, Panel, pisave) |
| `docs/07-pregled-projekta.md` | želiš vedeti, kaj je implementirano in kaj manjka |

## Ukazi

Backend (v `backend/`):

```bash
uv sync                                   # namestitev
uv run uvicorn app.main:app --reload --port 8989
uv run ruff check . && uv run ruff format --check .   # lint
uv run ruff format .                      # samodejno oblikovanje
uv run pytest                             # testi (brez baze se tests/db preskočijo)
```

Testi baze: `docker compose up -d postgres redis`, nato
`TEST_DATABASE_URL=postgresql+psycopg://rift:rift-dev-geslo@127.0.0.1:5432/rift_help_test uv run pytest`
(baza mora biti migrirana, glej README). Uporabi `127.0.0.1`, ne `localhost`.

Frontend (v `frontend/`):

```bash
npm install
npm run dev                               # http://localhost:3000
npm run lint                              # ESLint, --max-warnings=0
npm run test                              # Vitest
npx tsc --noEmit                          # preverjanje tipov
```

MCP strežnik (v `mcp-server/`): `uv sync`, `uv run pytest`, `uv run ruff check . && uv run ruff format --check .`
(navodila in orodja v `mcp-server/README.md`).

E2E (v `e2e/`, ob tekočem skladu): `npm ci && npx playwright install chromium && npx playwright test`.

Vse skupaj: `docker compose up -d --build` (frontend :3000, API :8989/docs).
Brez Riot ključa: `RIOT_API_MODE=fixtures`, preizkusni igralec `Luka#EUNE` (EUNE).

## Pravilo pred oddajo

Preden commitaš ali odpreš PR, **obvezno** poženi lint in teste dela, ki si ga spremenil:

1. backend: `uv run ruff check . && uv run ruff format --check . && uv run pytest`
2. frontend: `npm run lint && npx tsc --noEmit && npm run test`
3. mcp-server: `uv run ruff check . && uv run ruff format --check . && uv run pytest`
   (CI ga ne poganja – lokalni zagon je obvezen). Ko spremeniš API, posodobi tudi `mcp-server/`.

Če kaj pade, popravi in ponovi. Ne oddajaj z rdečimi testi in ne izklapljaj pravil linterja.
CI (`ci-cd.yml`) poganja iste ukaze, ob PR še `e2e.yml` in `megalinter.yml` (Ruff `.ruff.toml`,
ESLint, jscpd, Semgrep `.semgrep/`, Trivy); vsi so obvezni za `main`. Bližnjic (`except: pass`,
prazen `catch`, `NotImplementedError`, `test.only`/`skip`) ne uporabljaj, Semgrep jih zavrne.

## Konvencije

- Python: Ruff (vrstica 100, `E F I B UP SIM`), tipi povsod, `str | None`, dataclass/dict za
  izhod modulov. Logika je v čistih funkcijah (brez baze) v `app/<domena>/`, routa samo bere
  iz baze in kliče funkcijo. Napake za uporabnika so slovenske (`HTTPException(..., "Analiza ne obstaja.")`).
- Novih komentarjev in docstringov v kodi ne dodajaj; imena funkcij naj povedo dovolj.
- Dolge f-nize (> 100 znakov) razbij v vmesno spremenljivko; `ruff format` jih ne skrajša sam (E501).
- Testi: `tests/test_<modul>.py` za čiste funkcije, `tests/db/test_<x>_api.py` za API.
  Imena testov so slovenski stavki: `def test_ob_zaostanku_drzi_val_pri_stolpu():`.
- TypeScript: komponente `PascalCase` v datotekah `kebab-case.tsx`, tipi in klici API v
  `src/lib/analysis.ts`, import prek `@/`. Paneli uporabljajo `Panel` iz `components/ui/panel`
  in Tailwind razrede teme (`text-primary`, `text-on-surface-variant`, `border-outline/40` ...).
- Git: veja `feat/…`, `fix/…`, `docs/…`; commit `feat: opis (#issue)`, `fix: …`, `docs: …`,
  `test: …`; spremembe v `main` samo prek PR. Lokalni `main` lahko sledi `upstream`
  (izvorni repozitorij), zato ga posodobi z `git fetch origin && git merge --ff-only origin/main`.

## Česa ne smeš spreminjati brez izrecne potrditve uporabnika

- `backend/alembic/versions/` (obstoječe migracije; novo ustvari samo z `alembic revision`),
- `.github/workflows/` (CI/CD in deploy),
- `.env`, `.env.*`, `frontend/.env.local`, `docker-compose.yml`, `backend/Dockerfile`, `backend/start-render.sh`,
- `backend/app/riot/fixtures/` (sintetični odgovori, na katere se zanašajo testi),
- `backend/uv.lock`, `frontend/package-lock.json` (samo prek `uv add` / `npm install`).

## Varnostne omejitve (`.claude/settings.json`)

- Branje in urejanje `.env`, `.env.*`, `*.pem`, `*.key` in `secrets/` je **prepovedano** (deny).
- Prepovedani ukazi: `rm -rf`, `git push --force`/`-f`, `git reset --hard`, `git clean -f`,
  `docker compose down -v`, `curl … | sh`.
- Urejanje migracij, workflowov in `docker-compose.yml` zahteva potrditev (ask).
- Hook `PostToolUse` (`.claude/hooks/format.mjs`) po vsakem urejanju samodejno požene
  `ruff format` + `ruff check --fix` za `.py` oziroma `eslint --fix` za `.ts/.tsx` datoteke.
- Žetoni (Riot, GitHub) se nikoli ne zapišejo v repozitorij; MCP jih bere iz okolja.
- `.claude/settings.json` ureja samo uporabnik (agent si ne sme sam spreminjati dovoljenj);
  predlog spremembe zapiši v opis PR.

## MCP (`.mcp.json`)

- `github` – issues, PR in pregled CI; žeton iz okoljske spremenljivke `GITHUB_PERSONAL_ACCESS_TOKEN`.
- `playwright` – preverjanje UI v brskalniku (`http://localhost:3000`); posnetke shrani v
  `.playwright-mcp/` (v `.gitignore`), za dokumentacijo jih kopiraj v `docs/specs/NNN-*/slike/`.
- `rift-help` – lasten MCP strežnik (`mcp-server/`): analiza tekme, načrt igre, build, raven
  razlage. Potrebuje `RIFT_AGENT_EMAIL`, `RIFT_AGENT_PASSWORD` (račun agenta) in `RIFT_API_URL`.
  Uporabi ga, ko moraš preveriti delovanje aplikacije z vidika uporabnika (namesto ročnih `curl`).

## Skilli (`.claude/skills/`)

- `specifikacijski-tok` – nova uporabniška zgodba: spec.md → plan.md → tasks.md → implementacija.
- `nova-api-koncna-tocka` – nova končna točka FastAPI s testi.
- `nov-panel-analize` – nov panel na strani analize (tip, klic API, komponenta, test).
- `pisanje-adr` – nov ADR po predlogi.
- `skladnost-s-specifikacijami` – po združitvi PR primerja spremembe s spec in ADR (poročilo v
  `docs/pregledi/`).
