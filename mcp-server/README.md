# rift-help – MCP strežnik za RIFT_HELP

MCP strežnik, prek katerega kodirni agent (Claude Code, Cursor …) **uporablja** aplikacijo
RIFT_HELP: zažene analizo aktivne tekme, prebere načrt igre in priporočilo builda ter nastavi
raven razlage. Napisan je z uradnim Python SDK ([`mcp`](https://github.com/modelcontextprotocol/python-sdk),
`MCPServer`), teče lokalno prek **stdio** in kliče obstoječi REST API backenda (lokalnega ali
nameščenega na Render).

```
agent ──MCP (stdio)──► rift-mcp ──HTTPS + Bearer JWT──► FastAPI backend (/auth, /analyses …)
```

## Poverilnice

Strežnik se prijavi z **ločenim uporabniškim računom za agenta** prek obstoječe prijave
(`POST /auth/login`, JWT dostopni žeton, ob poteku se prijavi znova). Poverilnice prebere samo iz
okoljskih spremenljivk – v repozitoriju jih ni.

| Spremenljivka | Pomen | Privzeto |
|---|---|---|
| `RIFT_API_URL` | naslov backenda | `http://localhost:8989` |
| `RIFT_AGENT_EMAIL` | e-pošta računa agenta | – (obvezno) |
| `RIFT_AGENT_PASSWORD` | geslo računa agenta | – (obvezno) |

Račun agenta ustvariš enkrat (lokalno ali na `https://rirs-api.onrender.com`):

```bash
curl -X POST "$RIFT_API_URL/auth/register" -H "Content-Type: application/json" \
  -d '{"email": "agent@example.com", "password": "<dolgo-geslo>"}'
```

ali v aplikaciji na strani `/registracija`.

## Zagon

Predpogoj: [uv](https://docs.astral.sh/uv/) in delujoč backend (`docker compose up -d --build`
v korenu ali nameščen API).

```bash
cd mcp-server
uv sync
uv run rift-mcp            # stdio strežnik (zažene ga agent, ročno samo za preizkus)
uv run pytest              # testi (23)
uv run ruff check . && uv run ruff format --check .
```

**Claude Code:** strežnik je že v [`.mcp.json`](../.mcp.json) v korenu (`rift-help`). Pred
zagonom agenta nastavi spremenljivke, npr. v PowerShellu:

```powershell
$env:RIFT_API_URL = "https://rirs-api.onrender.com"   # ali http://localhost:8989
$env:RIFT_AGENT_EMAIL = "agent@example.com"
$env:RIFT_AGENT_PASSWORD = "<geslo>"
claude                                               # v korenu repozitorija, nato /mcp
```

**MCP Inspector** (ročni preizkus orodij v brskalniku):
`npx @modelcontextprotocol/inspector uv run --directory mcp-server rift-mcp`.

## Orodja

| Orodje | Vrsta | Argumenti (validacija) | Kaj naredi |
|---|---|---|---|
| `start_analysis` | pisanje | `riot_id` (vzorec `ime#oznaka`, 3–16 + 3–5 znakov), `platform` (enum `eun1`, `euw1` …) | `POST /analyses`, počaka do končnega stanja (≤ 45 s), vrne povzetek |
| `get_analysis` | branje | `analysis_id` (UUID) | `GET /analyses/{id}` – povzetek: ekipi, grožnje, matchup |
| `list_my_analyses` | branje | – | `GET /analyses` – analize računa agenta |
| `get_game_plan` | branje | `analysis_id` (UUID) | `GET /analyses/{id}/plan` – načrt igre po fazah (US-08) |
| `get_build_recommendation` | branje | `analysis_id`, `game_state` (`ahead`/`even`/`behind`), `level` (`beginner`/`intermediate`/`advanced`) | `GET /analyses/{id}/recommendation` – build, prilagojen ravni (US-13) |
| `set_explanation_level` | pisanje (idempotentno) | `level` (enum) | `PATCH /auth/me` – raven razlage v profilu agenta |
| `delete_analysis` | pisanje (destruktivno) | `analysis_id` (UUID) | `DELETE /analyses/{id}` |

Vhodne podatke preveri Pydantic **pred** klicem API (neveljaven Riot ID, platforma, UUID ali
raven vrne napako orodja). Napake backenda (404, 409, 422, 429) se vrnejo kot napaka orodja s
slovenskim sporočilom iz API. Orodja imajo oznake MCP (`readOnlyHint`, `destructiveHint`,
`idempotentHint`).

## Viri (resources)

| URI | Vsebina |
|---|---|
| `rift://podatkovni-model` | opis podatkovnega modela: polja analize, stanja, uporabnik, raven razlage, baza znanja |
| `rift://platforme` | veljavne platforme in preizkusni igralci za način `fixtures` |
| `rift://profil` | trenutni profil računa agenta (JSON iz `GET /auth/me`) |

## Poziv (prompt)

`priprava_na_tekmo(riot_id, platform)` – navodilo agentu, naj zažene analizo, prebere načrt in
build ter pripravi povzetek.

## Primer uporabe z agentom

Poziv v Claude Code (v korenu repozitorija, strežnik `rift-help` povezan):

> Prek MCP strežnika rift-help analiziraj tekmo igralca Luka#EUNE na eun1. Nato nastavi raven
> razlage na začetnik in mi na podlagi načrta igre in builda v petih točkah povej, kako naj igram.

Agent pri tem pokliče več orodij zapored:

1. `start_analysis` `{"riot_id": "Luka#EUNE", "platform": "eun1"}` → `status: completed`,
   Jinx proti Caitlyn, grožnje *Engage (Leona, Malphite, Vi)*.
2. `set_explanation_level` `{"level": "beginner"}`.
3. `get_game_plan` `{"analysis_id": "<id>"}` → linijska faza, sredina, pozna igra.
4. `get_build_recommendation` `{"analysis_id": "<id>", "level": "beginner"}` → ena varianta,
   razlogi brez številk.

Nato odgovori s povzetkom, npr. »Na levelih 1–3 drži val pri stolpu … prvi predmet Lord
Dominik's Regards, ker so nasprotniki tankovski (Leona, Malphite) …«.

## Struktura

```
src/rift_mcp/
  __init__.py    vstopna točka (rift-mcp)
  config.py      nastavitve iz okolja
  client.py      HTTP odjemalec za API (prijava, ponovna prijava, napake)
  summaries.py   zgoščeni povzetki analize za agenta
  resources.py   besedila virov
  server.py      MCPServer: orodja, viri, poziv
tests/           pytest (odjemalec z httpx.MockTransport, strežnik prek mcp.Client v pomnilniku)
```
