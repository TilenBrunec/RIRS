# RIFT_HELP

[![CI/CD](https://github.com/TilenBrunec/RIRS/actions/workflows/ci-cd.yml/badge.svg?branch=main)](https://github.com/TilenBrunec/RIRS/actions/workflows/ci-cd.yml)

**Nameščena aplikacija:** <https://rirs-tilen.vercel.app> · API: <https://rirs-api.onrender.com/docs>

Taktični pomočnik za League of Legends. Na podlagi aktivne tekme in zgodovine nasprotnikov predlaga build, rune in okna za boj (power spike), ter pokaže profil igralnega sloga nasprotnikov.

Podatki izključno iz uradnega **Riot Games API** in **Data Dragon**.

## Tehnološki sklad

| Del | Tehnologije |
|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI, SQLAlchemy, Alembic, Celery |
| ML | LightGBM, scikit-learn |
| Baza | PostgreSQL, Redis |
| Razvoj | Docker Compose, npm, uv |

## Struktura

```
backend/    FastAPI API, Celery delavci, ML modul
frontend/   Next.js aplikacija
docs/       zasnova, uporabniške zgodbe, wireframes, ADR
design/     HTML koncepti zaslonov (vizualni stil)
```

## Lokalni zagon

Predpogoji: Docker + Docker Compose, (opcijsko) Riot API ključ z [developer.riotgames.com](https://developer.riotgames.com).

```bash
git clone https://github.com/Valeri123car/RIRS.git
cd RIRS
cp .env.example .env        # po potrebi vpiši RIOT_API_KEY
docker compose up -d --build
```

| Storitev | Naslov |
|---|---|
| Frontend | http://localhost:3000 |
| API dokumentacija | http://localhost:8989/docs |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |

Če je kateri od portov zaseden, ga spremeni v `.env` (`FRONTEND_PORT`, `API_PORT`, `POSTGRES_PORT`, `REDIS_PORT`).
Ustavitev: `docker compose down` (z `-v` se izbriše tudi baza).

### Riot API

Riot API kliče samo modul `backend/app/riot/` (Account-V1, Summoner-V4, Spectator-V5, League-V4,
Match-V5).

- `RIOT_API_MODE=fixtures` (privzeto) vrača sintetične odgovore v obliki Riot API iz
  `backend/app/riot/fixtures/`, zato aplikacija deluje brez ključa. Na voljo so igralci platforme
  `eun1` (npr. `Luka#EUNE` je v aktivni tekmi, `Miha#EUNE` ni) in `Sara#EUW` na `euw1`. Za
  zbiralnik tekem ima `euw1` challenger ligo s 4 igralci in 3 tekme s časovnicami.
- `RIOT_API_MODE=live` kliče pravi Riot API in zahteva `RIOT_API_KEY` (razvojni ključ velja 24 ur)
  ter `REDIS_URL`. Klici so omejeni prek Redis na 20 / 1 s in 100 / 2 min za vsako regijo, skupno
  vsem procesom; ob `429` klient počaka `Retry-After` in poskusi znova.

### Prijava

API ima `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout` in `GET /auth/me`
(podrobnosti na `/docs`). Gesla so zgoščena z Argon2id. Prijava vrne kratkoživ dostopni žeton
(JWT, 15 min, glava `Authorization: Bearer ...`), osvežilni žeton (14 dni) pa je v piškotku
`HttpOnly` s potjo `/auth`. Potrebna je nastavitev `JWT_SECRET` (vsaj 32 znakov, glej `.env.example`);
v produkciji nastavi še `COOKIE_SECURE=true`. Z istega IP naslova je dovoljenih največ 10 poskusov
prijave v 15 minutah in 5 registracij na uro (nato 429 z glavo `Retry-After`; števci so v Redis).

**Preizkus povezave Riot računa (US-01) brez ključa:** registriraj se na `/registracija`, na
`/profil` vpiši `Luka#EUNE` (regija EUNE) in klikni *Začni verifikacijo*. V načinu `fixtures` se
pokaže gumb *Simuliraj zamenjavo ikone*, ki nadomesti zamenjavo ikone v odjemalcu igre; nato klikni
*Preveri*. `Sara#EUW` na regiji EUNE pokaže sporočilo, da igralca ni v regiji.

### Backend brez Dockerja

Predpogoj: [uv](https://docs.astral.sh/uv/). Baza teče v Dockerju (`docker compose up -d postgres redis`).

```bash
cd backend
uv sync                                            # namesti odvisnosti
export DATABASE_URL=postgresql+psycopg://rift:rift-dev-geslo@127.0.0.1:5432/rift_help
uv run alembic upgrade head                        # migracije
uv run uvicorn app.main:app --reload --port 8989   # API na http://127.0.0.1:8989
uv run ruff check .                                # linter
```

V Dockerju API migracije uveljavi sam ob zagonu.

**Delavec (Celery)** izvaja analize (klici Riot API). V Dockerju je storitev `worker`; lokalno ga
zaženeš z `uv run celery -A app.worker worker --loglevel=info` (potrebuje `REDIS_URL`). Analizo
zažene `POST /analyses` (vrne 202 in ID), stanje vrne `GET /analyses/{id}`. Napredek v živo pošilja
SSE tok `GET /analyses/{id}/events` (dogodek `progress` ob vsakem koraku, do končnega stanja), npr.
`curl -N http://127.0.0.1:8989/analyses/<id>/events`. Gost lahko zažene največ 3 analize na dan z
istega IP naslova (četrta vrne 429); števec je v Redis, prijavljeni uporabniki omejitve nimajo.

**Uvoz šampionov in predmetov** iz Data Dragon (potrebna je internetna povezava, ključ ne):

```bash
uv run python -m app.ddragon                     # zadnji patch
uv run python -m app.ddragon --version 16.22.1   # izbran patch
docker compose exec api python -m app.ddragon    # v Dockerju
```

Ukaz izpiše število novih, spremenjenih in nespremenjenih zapisov. Uvozijo se samo predmeti za
Summoner's Rift. Ocene šampionov (CC, zdravljenje, engage ...) se izpeljejo iz Riotovih oznak in
ročnih popravkov v `backend/app/ddragon/champion_overrides.json`. Ponovni uvoz posodobi imena,
cene, razrede šampionov (Tank, Mage ...) in oznako dokončanih predmetov, ne povozi pa ocen in
oznak, ki jih ureja administrator. Po nadgradnji baze (`alembic upgrade head`) uvoz poženi znova,
saj priporočila builda potrebujejo razrede in dokončane predmete.

**Priporočila builda (US-04):** analiza po profilu nasprotne sestave sestavi 3 variante builda
(standardna, varna, agresivna) z runami, dokončanimi predmeti in vrstnim redom sposobnosti.
Kandidatne builde oceni model LightGBM (`backend/app/recommend/model.py`), razlog za predmet izhaja
iz njegovega SHAP prispevka. Če aktivnega modela ni ali ima šampion v učnih podatkih manj kot 20
tekem, se uporabijo pravila v `backend/app/recommend/rules.py` (priporočilo je označeno z
"Priporočilo na podlagi pravil").

**Načrt igre po fazah (US-08):** `GET /analyses/{id}/plan` za končano analizo vrne tri dele
(linijska faza, sredina, pozna igra) z 2–3 točkami: upravljanje vala iz matchup kartice, opozorilo
o gankih nasprotnega junglerja, objektivi glede na okno moči ekipe (zgodnja/pozna igra iz razredov
šampionov in zbranih tekem) ter pozicioniranje glede na grožnje nasprotne sestave. Načrt se
izračuna ob zahtevi in se ne shranjuje (ADR-0009); na strani analize je panel *Načrt igre*.

**Raven razlage (US-13):** prijavljen igralec na `/profil` izbere raven *Začetnik*, *Srednji*
(privzeto) ali *Napreden* (`PATCH /auth/me` z `{"explanation_level": "beginner"}`). Priporočilo
builda se prilagodi z `GET /analyses/{id}/recommendation?level=...`: začetnik dobi eno varianto in
razloge brez številk, napreden vse variante, številke in pogoje za situacijske predmete.

Učenje modela iz zbranih tekem (glej zbiralnik spodaj):

```bash
uv run python -m app.ml              # nauči in shrani verzijo v ml_models (status trained)
uv run python -m app.ml --activate   # ... in jo aktivira, če je boljša od izhodišča
docker compose exec api python -m app.ml --activate
```

Ukaz izpiše AUC na testnih tekmah in AUC izhodiščnega modela brez značilk sestave. Aktivirati je
mogoče samo model z višjim AUC (ADR-0006); prejšnja aktivna verzija dobi status `retired`. Za
uporaben model je potrebnih več tisoč tekem.

**Zbiralnik tekem (US-07)** prenaša rangirane tekme za učenje modelov, samo prek uradnega Riot API
(ADR-0001): challenger liga platforme (League-V4) → zadnje rangirane solo tekme teh igralcev
(Match-V5, `queue=420`) → tekma in časovnica. Tekme se trajno shranijo v `matches` (celoten odgovor
v `raw`) in `match_participants` (statistika, predmeti in značilke zgodnje igre iz časovnice:
`cs_at_10`, `xp_at_10`, `gold_at_15`, `deaths_before_14`); igralci se dodajo v `riot_accounts` brez
uporabnika. Tekme, ki so že v bazi, se ne prenesejo znova (ADR-0005). Vsak zagon se zapiše v
`collector_runs` (začetek, konec, število igralcev in novih tekem, `success`/`error` s sporočilom).

```bash
uv run python -m app.collector                         # z nastavitvami iz .env
uv run python -m app.collector --players 2 --matches 5 # majhen preizkus
uv run python -m app.collector --platform eun1 --per-player 10 --no-timelines
docker compose exec api python -m app.collector        # v Dockerju
```

Zajem se privzeto sproži **ročno** (zgornji ukazi). Dnevni samodejni zagon je na voljo na zahtevo:
storitev `beat` (Celery beat) je v Compose profilu `beat` in se z navadnim `docker compose up` ne
zažene. Vklop: `docker compose --profile beat up -d` – ob `COLLECTOR_HOUR_UTC` pošlje nalogo
`collector.run`, izvede jo `worker` (samo dokler računalnik in Docker tečeta). Izklop:
`docker compose stop beat`. Lokalno brez Dockerja: `uv run celery -A app.worker beat --loglevel=info`
poleg delavca. Velikost zagona omejujejo `COLLECTOR_MAX_PLAYERS`, `COLLECTOR_MATCHES_PER_PLAYER` in
`COLLECTOR_MAX_NEW_MATCHES` (glej `.env.example`). Klici gredo skozi skupni Redis omejevalnik, zato
privzeti zagon (do 100 novih tekem s časovnicami ≈ 220 klicev) z razvojnim ključem traja približno
5 minut. Zadnje zagone vidiš z
`docker compose exec postgres psql -U rift -d rift_help -c "select * from collector_runs order by id desc limit 5"`.

**Testi:** `uv run pytest`. Testi baze se izvedejo samo, če je nastavljen `TEST_DATABASE_URL` (migrirana baza; podatki se po vsakem testu razveljavijo). Uporabi ločeno bazo, da testi ne trčijo v podatke, ki jih ustvariš v aplikaciji (npr. povezan Riot račun):

```bash
docker compose exec postgres psql -U rift -d rift_help -c "CREATE DATABASE rift_help_test OWNER rift;"
export TEST_DATABASE_URL=postgresql+psycopg://rift:rift-dev-geslo@127.0.0.1:5432/rift_help_test
DATABASE_URL=$TEST_DATABASE_URL uv run alembic upgrade head
uv run pytest
```

Podobno test omejevalnika klicev na pravem Redisu zahteva `TEST_REDIS_URL` (sicer se uporabi `fakeredis`):

```bash
TEST_REDIS_URL=redis://:rift-dev-geslo@127.0.0.1:6379/0 uv run pytest tests/riot
```

**Nova migracija** po spremembi modelov: `uv run alembic revision --autogenerate -m "opis"`; preglej ustvarjeno datoteko v `alembic/versions/`.

> Uporabi `127.0.0.1` namesto `localhost`: ta lahko kaže na IPv6 (`::1`), kjer baza ne posluša.

### Frontend brez Dockerja

Predpogoj: Node.js 20+.

```bash
cd frontend
cp .env.example .env.local    # naslov backend API
npm install
npm run dev                   # http://localhost:3000
npm run lint
npm run test:coverage         # Vitest + poročilo pokritosti v coverage/
```

## CI/CD (GitHub Actions)

Cevovod [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) se zažene ob vsakem pull
requestu v `main` in ob vsakem pushu na `main`. Joba `lint`, `build` in `test` tečejo vzporedno,
`deploy` pa samo ob pushu na `main` in samo, če so vsi trije uspešni.

| Faza | Kaj naredi |
|---|---|
| `lint` | Backend: `ruff check` in `ruff format --check`. Frontend: ESLint (`--max-warnings=0`). Vsaka napaka podre job. |
| `build` | Frontend: `vercel build` (Next.js) → artefakt `frontend-build`. Backend: Docker slika → artefakt `backend-image`. Predpomnjeni so npm, `.next/cache` in sloji Docker slike (GitHub Actions cache). |
| `test` | Backend: pytest (enotski testi in testi API na pravi bazi PostgreSQL in Redis kot servisnih vsebnikih). Frontend: Vitest. Poročila o pokritosti (`htmlcov/`, `coverage.xml`, `frontend/coverage/`) in JUnit → artefakt `coverage-reports`. Predpomnjen je uv cache. |
| `deploy` | Okolje `production`. Sliko iz `build` objavi v GHCR in sproži Render deploy hook (`imgURL`), prebuilt frontend iz `build` naloži na Vercel (`vercel deploy --prebuilt`), nato preveri `/health` in frontend. Aplikacija se ne gradi ponovno. |

Veja `main` je zaščitena: spremembe gredo prek pull requestov, joba `lint`, `build`, `test`,
`e2e` in `megalinter` morajo uspeti pred združitvijo.

### Dodatna preverjanja ob pull requestu

| Workflow | Job | Kaj naredi | Rezultat |
|---|---|---|---|
| [`e2e.yml`](.github/workflows/e2e.yml) | `e2e` | 5 E2E testov ([`e2e/tests/`](e2e/tests/), Playwright) nad celotnim skladom (Postgres, Redis, API, Celery, Next.js; `RIOT_API_MODE=fixtures`): registracija in prijava, povezava Riot računa, analiza tekme, igralec ni v tekmi z izbrisom, raven razlage. | komentar k PR s tabelo; ob padcu **videoposnetki** v artefaktu `e2e-videos` (povezava v komentarju) |
| [`megalinter.yml`](.github/workflows/megalinter.yml) | `megalinter` | MegaLinter ([`.mega-linter.yml`](.mega-linter.yml)) samo nad spremenjeno kodo: Ruff ([`.ruff.toml`](.ruff.toml)), ESLint, jscpd (prag 3 %, [`.jscpd.json`](.jscpd.json)), Semgrep (varnostni nabori + [bližnjice agentov](.semgrep/agentne-bliznjice.yml)), Trivy (odvisnosti, Dockerfile). | komentar MegaLinter k PR, artefakt `megalinter-reports` |
| [`agent-scan.yml`](.github/workflows/agent-scan.yml) | `agent-scan` | Snyk Agent Scan za `.mcp.json` in `.claude/skills/`; samo ob spremembi konfiguracije agenta, strežniki MCP se ne zaženejo. Potrebuje secret `SNYK_TOKEN`. | komentar k PR z izpisom skenerja |

Lokalno: E2E `cd e2e && npx playwright test` (ob `docker compose up`), pravila Semgrep
`semgrep --test` nad kopijo mape `.semgrep/`. Skladnost združenega PR s specifikacijami in ADR-ji
preveri agent s skillom [`skladnost-s-specifikacijami`](.claude/skills/skladnost-s-specifikacijami/SKILL.md)
(primer: [`docs/pregledi/skladnost-pr-8.md`](docs/pregledi/skladnost-pr-8.md)).

### Nastavitev namestitve

**Render** (backend, brezplačno):

1. Ustvari *PostgreSQL* in *Key Value* (Redis) bazo.
2. Ustvari *Web Service* → *Existing image* → `ghcr.io/<uporabnik>/rirs-api:latest` (paket v GHCR
   nastavi na javen ali v Render dodaj registry credential). *Docker Command*: `./start-render.sh`
   (migracije + Celery delavec + API v enem vsebniku).
3. Okoljske spremenljivke: `DATABASE_URL` (Internal URL baze), `REDIS_URL` (Internal URL Key
   Value), `JWT_SECRET`, `COOKIE_SECURE=true`, `COOKIE_SAMESITE=none`,
   `CORS_ORIGINS=["https://<frontend>.vercel.app"]`, `RIOT_API_MODE=fixtures`.
4. *Settings → Deploy Hook* → kopiraj URL.

**Vercel** (frontend): ustvari projekt (framework Next.js, brez povezave na Git), v
*Account Settings → Tokens* ustvari žeton; `orgId` in `projectId` sta v *Project Settings*.

**GitHub** (`Settings`):

- *Environments → production → secrets*: `RENDER_DEPLOY_HOOK_URL`, `VERCEL_TOKEN`,
  `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`.
- *Secrets and variables → Actions → Variables*: `PRODUCTION_API_URL` (npr.
  `https://rirs-api.onrender.com`, vgradi se v frontend ob gradnji) in `PRODUCTION_FRONTEND_URL`.

Šampione in predmete iz Data Dragon uvozi `start-render.sh` ob vsakem zagonu (uvoz je
idempotenten), zato lupina na Render ni potrebna.

## Agentno programiranje

Projekt je pripravljen za delo s kodirnim agentom **Claude Code** (Anthropic). Agent v
repozitoriju najde navodila, kontekst, ponovljive postopke, povratne informacije in MCP.

**Zagon:** namesti Claude Code (`npm install -g @anthropic-ai/claude-code`), v korenu
repozitorija poženi `claude` (ali razširitev za VS Code). Ob prvem zagonu potrdi MCP strežnike iz
`.mcp.json`. Za GitHub MCP pred zagonom nastavi okoljsko spremenljivko
`GITHUB_PERSONAL_ACCESS_TOKEN` (fine-grained žeton z dostopom do tega repozitorija); stanje
strežnikov preveriš z `/mcp`.

| Datoteka | Namen |
|---|---|
| [`AGENTS.md`](AGENTS.md) | glavna navodila: ukazi, struktura, dokumentacija, konvencije, prepovedani deli, pravilo lint + testi pred oddajo |
| [`CLAUDE.md`](CLAUDE.md) | uvozi `AGENTS.md` (`@AGENTS.md`) za Claude Code |
| [`.mcp.json`](.mcp.json) | MCP strežniki `github` (issues, PR, CI; žeton iz okolja), `playwright` (preverjanje UI) in `rift-help` (lasten strežnik aplikacije, poverilnice agenta iz okolja) |
| `.claude/settings.json` | dovoljenja: prepovedano branje `.env`/ključev, `rm -rf`, `git push --force`, `git reset --hard`; potrditev za migracije in workflowe; hook za formatiranje |
| [`.claude/hooks/format.mjs`](.claude/hooks/format.mjs) | po vsakem urejanju `ruff format` + `ruff check --fix` (Python) oz. `eslint --fix` (TS); napake vrne agentu |
| [`.claude/skills/specifikacijski-tok/`](.claude/skills/specifikacijski-tok/SKILL.md) | nova uporabniška zgodba: spec → plan → tasks → implementacija (s predlogami) |
| [`.claude/skills/nova-api-koncna-tocka/`](.claude/skills/nova-api-koncna-tocka/SKILL.md) | nova končna točka FastAPI s testi |
| [`.claude/skills/nov-panel-analize/`](.claude/skills/nov-panel-analize/SKILL.md) | nov panel na strani analize (slog, tipi, Vitest) |
| [`.claude/skills/pisanje-adr/`](.claude/skills/pisanje-adr/SKILL.md) | nov ADR po predlogi |
| [`mcp-server/`](mcp-server/README.md) | lasten MCP strežnik `rift-help`: agent prek njega uporablja aplikacijo (analiza, načrt igre, build, raven razlage) |
| [`docs/specs/`](docs/specs/) | specifikacije funkcionalnosti (`001-nacrt-igre-po-fazah`: spec, plan, tasks) |
| [`docs/adr/`](docs/adr/) | arhitekturne odločitve (ADR-0001 do ADR-0009) |

## Razvojni proces

- Naloge: GitHub Issues, označene z uporabniško zgodbo (npr. `US-03`)
- Napredek: GitHub Project board (To Do / Doing / Done)
- Vsaka sprememba na ločeni veji → Pull Request z `Closes #<issue>`
- Commit sporočila: `feat: ... (#12)`, `fix: ...`, `docs: ...`

## Dokumentacija

Glej mapo [docs/](docs/).
