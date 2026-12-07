from app.models.champion import Champion, DamageProfile
from app.plan.phases import (
    build_game_plan,
    champion_scaling,
    jungle_warning,
    team_window,
    wave_plan,
)


def champ(cid, name, classes=("Fighter",), **ratings):
    return Champion(
        id=cid,
        slug=name,
        name=name,
        classes=list(classes),
        damage_profile=DamageProfile.PHYSICAL,
        stats={},
        spells=[],
        cc=ratings.get("cc", 0),
        healing=ratings.get("healing", 0),
        engage=ratings.get("engage", 0),
        burst=ratings.get("burst", 0),
        tank=ratings.get("tank", 0),
        poke=ratings.get("poke", 0),
    )


def matchup(windows, opponent="Darius"):
    return {
        "opponent": {"id": 122, "name": opponent} if opponent else None,
        "windows": windows,
    }


def window(start, end, state, reason="zgodnja igra – osnovne statistike in prve sposobnosti"):
    return {"from": start, "to": end, "state": state, "reason": reason}


SCALERS = [
    champ(1, "Jinx", ("Marksman",)),
    champ(2, "Kayle", ("Marksman",)),
    champ(3, "Orianna", ("Mage",)),
]
EARLY = [
    champ(11, "Zed", ("Assassin",)),
    champ(12, "Talon", ("Assassin",)),
    champ(13, "Renekton", ("Fighter",)),
]

COMP = {
    "threats": [
        {"key": "engage", "label": "Engage", "champions": ["Leona", "Malphite"]},
        {"key": "healing", "label": "Zdravljenje", "champions": ["Soraka"]},
        {"key": "poke", "label": "Poke", "champions": ["Xerath"]},
    ]
}


def test_okno_ekipe_pozno_ko_ekipa_bolje_skalira():
    result = team_window(SCALERS, EARLY)

    assert result["key"] == "late"
    assert "Jinx" in result["reason"]


def test_okno_ekipe_zgodaj_ko_nasprotniki_bolje_skalirajo():
    result = team_window(EARLY, SCALERS)

    assert result["key"] == "early"
    assert "Zed" in result["reason"] and "Jinx" in result["reason"]


def test_okno_ekipe_izenaceno_brez_podatkov():
    assert team_window([], SCALERS)["key"] == "even"
    assert team_window(EARLY, EARLY)["key"] == "even"


def test_okno_ekipe_uposteva_zbrane_tekme():
    jinx = SCALERS[0]
    phases = {jinx.id: {"early": 0.40, "late": 0.60}}

    assert champion_scaling(jinx, phases) > champion_scaling(jinx)


def test_val_ob_zaostanku_zamrzni_pri_stolpu():
    point = wave_plan(matchup([window(1, 4, "disadvantage")]))

    assert point["kind"] == "wave"
    assert "Zamrzni" in point["text"]
    assert "Darius" in point["reason"] and "levelih 1–4" in point["reason"]


def test_val_ob_prednosti_pocasi_gradi_in_potisni():
    point = wave_plan(matchup([window(2, 3, "advantage"), window(9, 12, "disadvantage")]))

    assert "Počasi gradi" in point["text"]
    assert "levelih 2–3" in point["reason"]


def test_val_brez_nasprotnika_izenacen_matchup():
    point = wave_plan(matchup([], opponent=None))

    assert "hitro potisni" in point["text"]
    assert "ni določen" in point["reason"]


def test_val_ignorira_okna_po_levelu_6():
    point = wave_plan(matchup([window(11, 18, "disadvantage")]))

    assert "hitro potisni" in point["text"]
    assert "izenačen" in point["reason"]


def test_jungler_z_engageom_sprozi_opozorilo():
    point = jungle_warning(champ(64, "Lee Sin", engage=3, cc=1))

    assert point["kind"] == "jungle"
    assert "Lee Sin" in point["text"] and "engage" in point["text"]


def test_jungler_brez_engagea_in_cc_ni_opozorila():
    assert jungle_warning(champ(28, "Evelynn", engage=1, cc=1)) is None
    assert jungle_warning(None) is None


def test_nacrt_ima_tri_dele_z_dvema_do_tremi_tockami():
    plan = build_game_plan(
        SCALERS,
        EARLY,
        champ(64, "Lee Sin", engage=3),
        matchup([window(1, 3, "disadvantage"), window(6, 8, "advantage")]),
        COMP,
    )

    assert [p["key"] for p in plan["phases"]] == ["lane", "mid", "late"]
    assert [p["label"] for p in plan["phases"]] == ["Linijska faza", "Sredina igre", "Pozna igra"]
    for phase in plan["phases"]:
        assert 2 <= len(phase["points"]) <= 3


def test_linijska_faza_vsebuje_val_z_razlogom():
    plan = build_game_plan(SCALERS, EARLY, None, matchup([window(1, 3, "advantage")]), COMP)
    lane = plan["phases"][0]["points"]

    assert lane[0]["kind"] == "wave" and lane[0]["reason"]


def test_sredina_poveze_objektiv_z_oknom_ekipe():
    late_plan = build_game_plan(SCALERS, EARLY, None, matchup([]), COMP)
    early_plan = build_game_plan(EARLY, SCALERS, None, matchup([]), COMP)

    late_objective = late_plan["phases"][1]["points"][0]
    early_objective = early_plan["phases"][1]["points"][0]
    assert late_objective["kind"] == "objective" and "Barona" in late_objective["text"]
    assert early_objective["kind"] == "objective" and "zmaje" in early_objective["text"]
    assert late_plan["team_window"]["reason"] in late_objective["reason"]


def test_sredina_izenacene_igre_uporabi_okno_prednosti_v_liniji():
    plan = build_game_plan(EARLY, EARLY, None, matchup([window(6, 9, "advantage")]), COMP)
    objective = plan["phases"][1]["points"][0]

    assert "levelih 6–9" in objective["text"] and "zmaju" in objective["text"]


def test_pozna_igra_pozicioniranje_proti_najmocnejsi_grozniji():
    plan = build_game_plan(SCALERS, EARLY, None, matchup([]), COMP)
    late = plan["phases"][2]["points"]

    assert late[0]["kind"] == "position"
    assert "frontlineom" in late[0]["text"]
    assert "Leona, Malphite" in late[0]["reason"]
    assert "Soraka" in late[1]["reason"]


def test_nacrt_brez_baze_znanja_vrne_splosne_nasvete():
    plan = build_game_plan([], [], None, None, None)

    assert plan["team_window"]["key"] == "even"
    assert all(2 <= len(p["points"]) <= 3 for p in plan["phases"])
    assert plan["phases"][2]["points"][0]["reason"] == "Nasprotna sestava nima izrazite grožnje."
