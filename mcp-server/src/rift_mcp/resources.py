DATA_MODEL = """# RIFT_HELP – podatkovni model za agenta

## Analiza aktivne tekme (`live_analyses`)

Analiza nastane z `start_analysis`; delavec jo izvede v korakih
`pending → capturing → profiling → recommending → completed`. Končna stanja so `completed`,
`not_in_game` (igralec ni v tekmi) in `failed`.

| Polje | Pomen |
|---|---|
| `id` | UUID analize; uporabi ga v vseh ostalih orodjih |
| `game_name`, `tag_line`, `platform` | Riot ID in platforma (npr. `eun1`) analiziranega igralca |
| `participants` | 10 udeležencev: `riot_id`, `team_id` (100/200), `champion_id`, `champion_name`, `is_target` |
| `enemy_comp` | profil nasprotne sestave (US-03): `damage.physical/magic` v %, `threats` (največ 5) |
| `recommendation` | build (US-04): `source` (`rules`/`model`), `variants` (standardna, varna, agresivna) z `runes`, `items` (`name`, `reason`), `skill_order` |
| `matchup` | matchup kartica (US-05): `opponent`, `levels` (1–18, delež moči), `windows` (`advantage`/`disadvantage`), `tips` |
| `style` | profil sloga nasprotnikov (US-06) po `puuid` |

Načrt igre (US-08, `get_game_plan`) se izračuna ob zahtevi: `team_window` (`early`/`even`/`late`)
in `phases` (`lane`, `mid`, `late`) z 2–3 točkami (`kind`, `text`, `reason`).

## Uporabnik (`users`)

| Polje | Pomen |
|---|---|
| `email` | prijava agenta (RIFT_AGENT_EMAIL) |
| `role` | `player`, `coach` ali `admin` |
| `explanation_level` | raven razlage (US-13): `beginner` (ena varianta, brez številk), `intermediate` (privzeto), `advanced` (vse variante, številke, pogoji za situacijske predmete) |

## Baza znanja

- `champions`: razredi (`Tank`, `Mage` …), profil škode in ocene 0–3 (`cc`, `healing`, `engage`,
  `burst`, `tank`, `poke`) iz Data Dragon in ročnih popravkov.
- `items`: predmeti Summoner's Rift z oznakami (`anti_heal`, `armor` …) in `completed`.
- `matches`, `match_participants`: zbrane rangirane tekme za učenje modelov (US-07).

## Omejitve

- Analiza zahteva igralca v aktivni tekmi; v načinu `RIOT_API_MODE=fixtures` je to `Luka#EUNE`
  na `eun1` (`Miha#EUNE` ni v tekmi).
- Uporabnik vidi in briše samo svoje analize; agent ima svoj račun.
"""

PLATFORMS = """# Platforme in preizkusni igralci

| Platforma | Regija |
|---|---|
| `eun1` | EU Nordic & East (EUNE) |
| `euw1` | EU West |
| `tr1` | Turčija |
| `ru` | Rusija |
| `na1` | Severna Amerika |
| `br1` | Brazilija |
| `la1`, `la2` | Latinska Amerika |
| `kr` | Koreja |
| `jp1` | Japonska |

Preizkusni igralci (način `fixtures`, brez Riot ključa):

- `Luka#EUNE` na `eun1` – je v aktivni tekmi (Jinx).
- `Miha#EUNE` na `eun1` – ni v tekmi (`not_in_game`).
- `Sara#EUW` na `euw1` – obstaja samo na EUW.
"""
