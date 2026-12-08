import pytest

from app.models.user import ExplanationLevel
from app.recommend.explanation import CONDITIONS, adapt_recommendation, strip_numbers
from app.recommend.rules import COUNTERS, DEFENSE_REASONS

REASONS_WITH_NUMBERS = [
    "Oklep proti 80 % fizične škode nasprotne ekipe.",
    "Magični odpor proti 65 % magične škode nasprotne ekipe.",
    "Pogost predmet tega šampiona (42 % iger, 53 % zmag z njim).",
    "Zdravje in odpornosti za sprednjo linijo proti 60 % fizične in 40 % magične škode "
    "nasprotnikov.",
    "Poveča škodo, ker nasprotna ekipa nima izrazitih groženj (50 % fizične škode).",
    "Model ga priporoča zaradi sestave nasprotnikov: 60 % fizične škode (vpliv na oceno +1,2 %).",
    "Pogost predmet tega šampiona; tudi malo zdravljenja (3 od 15) nanj skoraj ne vpliva "
    "(vpliv na oceno 0,0 %).",
]


def recommendation():
    def variant(key):
        return {
            "key": key,
            "label": key,
            "score": 0.61,
            "runes": {
                "primary_tree": "Precision",
                "keystone": "Lethal Tempo",
                "secondary_tree": "Domination",
                "pick_rate": 40,
                "win_rate": 52,
            },
            "start_items": {
                "items": [{"id": 1055, "name": "Doran's Blade"}],
                "games": 30,
                "wins": 17,
            },
            "items": [
                {
                    "id": 3033,
                    "name": "Mortal Reminder",
                    "reason": "Zmanjša zdravljenje nasprotnikov (Soraka, Aatrox).",
                    "situational": "healing",
                },
                {
                    "id": 3031,
                    "name": "Infinity Edge",
                    "reason": "Pogost predmet tega šampiona (61 % iger, 54 % zmag z njim).",
                    "typical_minute": 14,
                },
            ],
            "skill_order": {"priority": ["Q", "W", "E"], "levels": ["Q"] * 18},
        }

    return {
        "source": "rules",
        "label": "Priporočilo na podlagi pravil",
        "variants": [variant("standard"), variant("safe"), variant("aggressive")],
    }


@pytest.mark.parametrize("reason", REASONS_WITH_NUMBERS)
def test_razlog_za_zacetnika_nima_stevilk(reason):
    simple = strip_numbers(reason)

    assert not any(ch.isdigit() for ch in simple), simple
    assert "%" not in simple and simple.endswith(".")


def test_odstranjevanje_stevilk_ohrani_slovnico_razloga():
    assert (
        strip_numbers("Oklep proti 80 % fizične škode nasprotne ekipe.")
        == "Oklep proti fizični škodi nasprotne ekipe."
    )
    assert strip_numbers("Pogost predmet tega šampiona (42 % iger, 53 % zmag z njim).") == (
        "Pogost predmet tega šampiona."
    )
    assert strip_numbers("Zmanjša zdravljenje nasprotnikov (Soraka).") == (
        "Zmanjša zdravljenje nasprotnikov (Soraka)."
    )


def test_vse_predloge_razlogov_pravil_so_brez_stevilk_za_zacetnika():
    templates = [c.reason.format(champions="Soraka") for c in COUNTERS.values()]
    templates += [r.format(share=70) for r in DEFENSE_REASONS.values()]

    for template in templates:
        assert not any(ch.isdigit() for ch in strip_numbers(template)), template


def test_zacetnik_vidi_eno_varianto_brez_statistik():
    result = adapt_recommendation(recommendation(), ExplanationLevel.BEGINNER)

    assert result["explanation_level"] == "beginner"
    [variant] = result["variants"]
    assert variant["key"] == "standard"
    assert "score" not in variant
    assert "pick_rate" not in variant["runes"] and "win_rate" not in variant["runes"]
    assert variant["start_items"] == {"items": [{"id": 1055, "name": "Doran's Blade"}]}
    assert all("typical_minute" not in item for item in variant["items"])
    assert variant["items"][1]["reason"] == "Pogost predmet tega šampiona."


def test_srednja_raven_ne_spremeni_priporocila():
    original = recommendation()

    result = adapt_recommendation(original, "intermediate")

    assert result["explanation_level"] == "intermediate"
    assert result["variants"] == original["variants"]


def test_napreden_vidi_pogoj_pri_situacijskem_predmetu():
    result = adapt_recommendation(recommendation(), ExplanationLevel.ADVANCED)

    assert len(result["variants"]) == 3
    anti_heal, core = result["variants"][0]["items"]
    assert anti_heal["condition"] == CONDITIONS["healing"]
    assert "condition" not in core
    assert core["typical_minute"] == 14


def test_prilagoditev_ne_spremeni_izvirnika():
    original = recommendation()

    adapt_recommendation(original, ExplanationLevel.BEGINNER)

    assert len(original["variants"]) == 3
    assert "%" in original["variants"][0]["items"][1]["reason"]


def test_vsak_situacijski_kljuc_pravil_ima_pogoj():
    assert set(COUNTERS) | set(DEFENSE_REASONS) <= set(CONDITIONS)
