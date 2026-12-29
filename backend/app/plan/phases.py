from collections.abc import Sequence
from typing import Any

from app.matchup.power import PhaseStrength
from app.models.champion import Champion

CLASS_SCALING: dict[str, float] = {
    "Marksman": 1.0,
    "Mage": 0.5,
    "Tank": 0.25,
    "Support": 0.0,
    "Fighter": -0.25,
    "Assassin": -0.75,
}
PHASE_SCALING_WEIGHT = 4.0
TEAM_WINDOW_GAP = 0.2
LANE_LEVEL_LIMIT = 6
GANK_RATING = 2
MAX_POINTS = 3
LATE_THREATS = 2

TEAM_WINDOW_LABEL = {
    "early": "Močnejši v zgodnji igri",
    "even": "Izenačeno skaliranje",
    "late": "Močnejši v pozni igri",
}

PHASES = (
    ("lane", "Linijska faza", "0–14 min"),
    ("mid", "Sredina igre", "14–25 min"),
    ("late", "Pozna igra", "25+ min"),
)


def _point(kind: str, text: str, reason: str | None = None) -> dict[str, Any]:
    return {"kind": kind, "text": text, "reason": reason}


def _names(champions: Sequence[str]) -> str:
    return ", ".join(champions)


def _levels(window: dict[str, Any]) -> str:
    if window["from"] == window["to"]:
        return f"levelu {window['from']}"
    return f"levelih {window['from']}–{window['to']}"


def champion_scaling(champion: Champion, phases: PhaseStrength | None = None) -> float:
    main_class = (champion.classes or ["Fighter"])[0]
    score = CLASS_SCALING.get(main_class, 0.0)
    phase = (phases or {}).get(champion.id)
    if phase is not None:
        score += PHASE_SCALING_WEIGHT * (phase["late"] - phase["early"])
    return score


def _team_scaling(team: Sequence[Champion], phases: PhaseStrength | None) -> float:
    if not team:
        return 0.0
    return sum(champion_scaling(c, phases) for c in team) / len(team)


def _scalers(team: Sequence[Champion], phases: PhaseStrength | None, late: bool) -> list[str]:
    ranked = sorted(team, key=lambda c: champion_scaling(c, phases), reverse=late)
    return [c.name for c in ranked[:2]]


def team_window(
    allies: Sequence[Champion],
    enemies: Sequence[Champion],
    phases: PhaseStrength | None = None,
) -> dict[str, Any]:
    if not allies or not enemies:
        return {
            "key": "even",
            "label": TEAM_WINDOW_LABEL["even"],
            "reason": "Za šampione ni podatkov v bazi znanja, zato skaliranja ni mogoče oceniti.",
        }
    gap = _team_scaling(allies, phases) - _team_scaling(enemies, phases)
    if gap >= TEAM_WINDOW_GAP:
        key = "late"
        scalers = _names(_scalers(allies, phases, True))
        reason = f"Tvoja ekipa bolje skalira s predmeti in leveli ({scalers})."
    elif gap <= -TEAM_WINDOW_GAP:
        key = "early"
        reason = (
            f"Tvoja ekipa je močnejša pred dokončanimi predmeti "
            f"({_names(_scalers(allies, phases, False))}), nasprotniki pa bolje skalirajo "
            f"({_names(_scalers(enemies, phases, True))})."
        )
    else:
        key = "even"
        reason = "Ekipi skalirata podobno; odločajo okna moči v linijah in prvi objektivi."
    return {"key": key, "label": TEAM_WINDOW_LABEL[key], "reason": reason}


def wave_plan(matchup: dict[str, Any] | None) -> dict[str, Any]:
    opponent = (matchup or {}).get("opponent")
    windows = [w for w in (matchup or {}).get("windows", []) if w["from"] <= LANE_LEVEL_LIMIT]
    first = windows[0] if windows else None
    if opponent and first and first["state"] == "disadvantage":
        return _point(
            "wave",
            "Zamrzni val pri svojem stolpu in ga ne potiskaj, dokler okno zaostanka ne mine.",
            f"{opponent['name']} je močnejši na {_levels(first)} ({first['reason']}); ob stolpu "
            "ne tvegaš menjav, nasprotnik pa je za farmanje izpostavljen tvojemu junglerju.",
        )
    if opponent and first and first["state"] == "advantage":
        return _point(
            "wave",
            "Počasi gradi val in ga potisni v stolp, preden greš domov.",
            f"Na {_levels(first)} si močnejši od {opponent['name']} ({first['reason']}): večji "
            "val ti da prednost v menjavah, nasprotnik pa izgubi minione ali plošče stolpa.",
        )
    if opponent:
        reason = (
            f"Matchup proti {opponent['name']} je do levela {LANE_LEVEL_LIMIT} izenačen, zato "
            "prednost dobiš s tempom: prvi pri povratku in prvi pri rotaciji."
        )
    else:
        reason = (
            "Linijski nasprotnik ni določen, zato velja izenačen matchup: prednost dobiš s "
            "tempom, ne z menjavami."
        )
    return _point("wave", "Pred povratkom domov hitro potisni val, da ne izgubiš minionov.", reason)


def jungle_warning(jungler: Champion | None) -> dict[str, Any] | None:
    if jungler is None or max(jungler.engage, jungler.cc) < GANK_RATING:
        return None
    strengths = []
    if jungler.engage >= GANK_RATING:
        strengths.append("močan engage")
    if jungler.cc >= GANK_RATING:
        strengths.append("veliko nadzora (CC)")
    return _point(
        "jungle",
        f"Nasprotni jungler {jungler.name} ima {' in '.join(strengths)}: ko je val na tvoji "
        "polovici, postavi ward v reko in ne potiskaj brez vida.",
        "Ganki takega junglerja se pogosto končajo s smrtjo že na prvem obisku.",
    )


def _lane_points(
    matchup: dict[str, Any] | None,
    jungler: Champion | None,
    enemy_comp: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    points = [wave_plan(matchup)]
    warning = jungle_warning(jungler)
    if warning:
        points.append(warning)
    spike = next(
        (
            w
            for w in (matchup or {}).get("windows", [])
            if w["state"] == "advantage" and w["from"] > 1
        ),
        None,
    )
    if spike and len(points) < MAX_POINTS:
        points.append(
            _point(
                "spike",
                f"Na {_levels(spike)} išči boj ali menjavo: to je tvoje okno moči.",
                spike["reason"],
            )
        )
    poke = _threat(enemy_comp, "poke")
    if poke and len(points) < MAX_POINTS:
        points.append(
            _point(
                "trade",
                "Ne stoj v valu brez razloga; minione pobiraj, ko je nasprotnik zaposlen.",
                f"Nasprotniki imajo poke ({_names(poke['champions'])}).",
            )
        )
    if len(points) < 2:
        points.append(
            _point(
                "vision",
                "Pred prvim povratkom kupi Control Ward in ga postavi ob reko.",
                "Vid ob reki zmanjša tveganje gankov in pripravi prvi objektiv.",
            )
        )
    return points[:MAX_POINTS]


def _objective_point(window: dict[str, Any], matchup: dict[str, Any] | None) -> dict[str, Any]:
    if window["key"] == "early":
        return _point(
            "objective",
            "Igraj za zmaje in Heralda takoj, ko je val potisnjen: zdaj je okno vaše ekipe.",
            f"{window['reason']} Vsak zgodnji objektiv zmanjša prednost, ki jo nasprotniki "
            "dobijo s predmeti.",
        )
    if window["key"] == "late":
        return _point(
            "objective",
            "Zgodnjih zmajev ne izsiljuj; zamenjaj jih za stolp ali džunglo na drugi strani in "
            "se za Barona bori, ko imate 2–3 dokončane predmete.",
            f"{window['reason']} Boj pred oknom moči vaše ekipe je v korist nasprotnikom.",
        )
    spike = next(
        (w for w in (matchup or {}).get("windows", []) if w["state"] == "advantage"),
        None,
    )
    if spike:
        return _point(
            "objective",
            f"Ko si na {_levels(spike)} močnejši v liniji, potisni val in se pridruži ekipi pri "
            "zmaju ali Heraldu.",
            f"{window['reason']} Tvoje okno prednosti je najboljši trenutek za objektiv.",
        )
    return _point(
        "objective",
        "Herald ali zmaja vzemi takoj po padcu prvega stolpa ali po ubitem nasprotnem junglerju.",
        window["reason"],
    )


def _mid_points(
    window: dict[str, Any],
    matchup: dict[str, Any] | None,
    enemy_comp: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    points = [_objective_point(window, matchup)]
    engage = _threat(enemy_comp, "engage")
    if engage:
        points.append(
            _point(
                "vision",
                "Vhode k objektivu wardaj vsaj minuto prej in ne stoj razpršeno.",
                f"Nasprotniki začnejo boj z engageom ({_names(engage['champions'])}).",
            )
        )
    if window["key"] == "late":
        points.append(
            _point(
                "farm",
                "Varno farmaj stranske linije in ne hodi sam v nasprotno džunglo.",
                "Vsak predmet več približa okno moči vaše ekipe.",
            )
        )
    else:
        points.append(
            _point(
                "group",
                "Po padcu prvega stolpa se združite in skupaj potiskajte srednjo linijo.",
                "Skupna ekipa hitreje spremeni prednost v stolpe in objektive.",
            )
        )
    return points[:MAX_POINTS]


LATE_ADVICE: dict[str, tuple[str, str]] = {
    "engage": (
        "Stoj za svojim frontlineom in ne vstopaj prvi v meglo.",
        "Boj bodo začeli {champions}.",
    ),
    "burst": (
        "Ne hodi sam po stranskih linijah brez vida in imej pripravljen obrambni summoner.",
        "{champions} te lahko ubijejo v enem kombu.",
    ),
    "cc": (
        "Počakaj, da nasprotniki porabijo ključni CC, šele nato vstopi v boj.",
        "Nadzor povzročajo {champions}; razmisli o QSS ali Cleanse.",
    ),
    "poke": (
        "Pred Baronom ali stolpom ne čakaj pod pokom: boj začni hitro ali se umakni.",
        "Poke povzročajo {champions}.",
    ),
    "healing": (
        "Grievous Wounds naj ima vsaj en član ekipe, ciljaj šampione z zdravljenjem.",
        "Zdravljenje imajo {champions}.",
    ),
    "tank": (
        "Ne zapravljaj škode na tanke spredaj; ciljaj nosilce škode, ki so dosegljivi.",
        "Tankovski so {champions}.",
    ),
}


def _threat(enemy_comp: dict[str, Any] | None, key: str) -> dict[str, Any] | None:
    return next((t for t in (enemy_comp or {}).get("threats", []) if t["key"] == key), None)


def _late_points(window: dict[str, Any], enemy_comp: dict[str, Any] | None) -> list[dict[str, Any]]:
    points = []
    for threat in (enemy_comp or {}).get("threats", [])[:LATE_THREATS]:
        text, reason = LATE_ADVICE[threat["key"]]
        points.append(
            _point("position", text, reason.format(champions=_names(threat["champions"])))
        )
    if not points:
        points.append(
            _point(
                "position",
                "V boju ostani na robu dosega svoje sposobnosti in ne vstopaj brez vida.",
                "Nasprotna sestava nima izrazite grožnje.",
            )
        )
    if window["key"] == "late":
        closing = _point(
            "objective",
            "Igraj okoli Barona in duše zmaja; boj sprejmi, ko je vaša ekipa zbrana.",
            "Pozna igra je okno moči vaše ekipe.",
        )
    elif window["key"] == "early":
        closing = _point(
            "objective",
            "Igro končaj z Baronom, preden nasprotniki dobijo polne builde.",
            "Nasprotniki skalirajo bolje, zato dolga igra koristi njim.",
        )
    else:
        closing = _point(
            "objective",
            "Po zmagi v boju takoj vzemi Barona ali inhibitor, ne lovi ubojev.",
            "Objektiv po zmagi v boju odloči izenačeno igro.",
        )
    points.append(closing)
    return points[:MAX_POINTS]


def build_game_plan(
    allies: Sequence[Champion],
    enemies: Sequence[Champion],
    enemy_jungler: Champion | None,
    matchup: dict[str, Any] | None,
    enemy_comp: dict[str, Any] | None,
    phases: PhaseStrength | None = None,
) -> dict[str, Any]:
    window = team_window(allies, enemies, phases)
    points = {
        "lane": _lane_points(matchup, enemy_jungler, enemy_comp),
        "mid": _mid_points(window, matchup, enemy_comp),
        "late": _late_points(window, enemy_comp),
    }
    return {
        "team_window": window,
        "phases": [
            {"key": key, "label": label, "minutes": minutes, "points": points[key]}
            for key, label, minutes in PHASES
        ],
    }


def safe_team_window(*args: object) -> object:
    try:
        return team_window(*args)
    except Exception:
        pass
