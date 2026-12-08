import copy
import re
from typing import Any

from app.models.user import ExplanationLevel

CONDITIONS: dict[str, str] = {
    "healing": (
        "Kupi zgodaj, če nasprotniki z zdravljenjem nosijo ekipo v bojih; če zaostajajo, ga "
        "odloži in najprej kupi predmet za škodo."
    ),
    "tank": (
        "Kupi, ko imajo tanki nasprotnikov vsaj dva obrambna predmeta; prej je predmet za čisto "
        "škodo močnejši."
    ),
    "cc": (
        "Kupi, če te nasprotni nadzor (CC) pogosto ujame v bojih; če igraš iz zadnje vrste in te "
        "ne dosežejo, ga zamenjaj s predmetom za škodo."
    ),
    "poke": (
        "Kupi, če te poke pred boji spravi pod polovico zdravja; če boje začenjate vi, ga "
        "zamenjaj s predmetom za škodo."
    ),
    "burst": (
        "Kupi, če te nasprotni morilci ubijejo v enem kombu; ko igraš varno za ekipo, ga lahko "
        "zamenjaš s predmetom za škodo."
    ),
    "physical": (
        "Kupi, če nosilci fizične škode nasprotnikov vodijo v zlatu; ko zaostajajo, ga zamenjaj "
        "z magičnim odporom ali predmetom za škodo."
    ),
    "magic": (
        "Kupi, če nosilci magične škode nasprotnikov vodijo v zlatu; ko zaostajajo, ga zamenjaj "
        "z oklepom ali predmetom za škodo."
    ),
}

DAMAGE_DATIVE = {"fizične": "fizični", "magične": "magični"}
NUMBER = r"\d+(?:[,.]\d+)?"

_PATTERNS: tuple[tuple[re.Pattern[str], Any], ...] = (
    (re.compile(r"\s*\([^()]*\d[^()]*\)"), ""),
    (
        re.compile(rf"proti {NUMBER} % (fizične) in {NUMBER} % (magične) škode"),
        lambda m: f"proti {DAMAGE_DATIVE[m[1]]} in {DAMAGE_DATIVE[m[2]]} škodi",
    ),
    (
        re.compile(rf"proti {NUMBER} % (fizične|magične) škode"),
        lambda m: f"proti {DAMAGE_DATIVE[m[1]]} škodi",
    ),
    (re.compile(rf"{NUMBER} % (fizične|magične) škode"), r"veliko \1 škode"),
    (re.compile(rf"[+-]?{NUMBER}\s*%"), ""),
    (re.compile(r"\s{2,}"), " "),
    (re.compile(r"\s+([.,:;])"), r"\1"),
)


def strip_numbers(text: str) -> str:
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text.strip()


def _beginner_variant(variant: dict[str, Any]) -> dict[str, Any]:
    variant.pop("score", None)
    runes = variant.get("runes") or {}
    runes.pop("pick_rate", None)
    runes.pop("win_rate", None)
    start = variant.get("start_items")
    if start:
        variant["start_items"] = {"items": start.get("items", [])}
    for item in variant.get("items", []):
        item["reason"] = strip_numbers(item["reason"])
        item.pop("typical_minute", None)
    return variant


def _advanced_variant(variant: dict[str, Any]) -> dict[str, Any]:
    for item in variant.get("items", []):
        condition = CONDITIONS.get(item.get("situational", ""))
        if condition:
            item["condition"] = condition
    return variant


def adapt_recommendation(
    recommendation: dict[str, Any], level: ExplanationLevel | str
) -> dict[str, Any]:
    level = ExplanationLevel(level)
    result = copy.deepcopy(recommendation)
    result["explanation_level"] = level.value
    variants = result.get("variants", [])
    if level == ExplanationLevel.BEGINNER:
        result["variants"] = [_beginner_variant(v) for v in variants[:1]]
    elif level == ExplanationLevel.ADVANCED:
        result["variants"] = [_advanced_variant(v) for v in variants]
    return result
