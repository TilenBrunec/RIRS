from typing import Any


def _participant(p: dict[str, Any]) -> dict[str, Any]:
    return {
        "riot_id": p.get("riot_id"),
        "champion": p.get("champion_name") or f"#{p.get('champion_id')}",
        "is_target": bool(p.get("is_target")),
    }


def summarize_analysis(analysis: dict[str, Any]) -> dict[str, Any]:
    participants = analysis.get("participants") or []
    target = next((p for p in participants if p.get("is_target")), None)
    team = target["team_id"] if target else None
    summary: dict[str, Any] = {
        "id": analysis["id"],
        "status": analysis["status"],
        "error": analysis.get("error"),
        "player": f"{analysis.get('game_name')}#{analysis.get('tag_line')}",
        "platform": analysis.get("platform"),
        "champion": target.get("champion_name") if target else None,
        "allies": [_participant(p) for p in participants if p.get("team_id") == team],
        "enemies": [_participant(p) for p in participants if p.get("team_id") != team],
    }
    comp = analysis.get("enemy_comp")
    if comp:
        summary["enemy_comp"] = {
            "damage": comp.get("damage"),
            "threats": [
                {"label": t["label"], "level": t["level"], "champions": t["champions"]}
                for t in comp.get("threats", [])
            ],
        }
    matchup = analysis.get("matchup")
    if matchup:
        summary["matchup"] = {
            "role": matchup.get("role"),
            "opponent": (matchup.get("opponent") or {}).get("name"),
            "windows": matchup.get("windows", []),
            "tips": matchup.get("tips", []),
        }
    recommendation = analysis.get("recommendation")
    if recommendation:
        summary["build_source"] = recommendation.get("label")
        summary["build_variants"] = [v.get("label") for v in recommendation.get("variants", [])]
    return summary


def summarize_list(analyses: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "id": a["id"],
            "status": a["status"],
            "player": f"{a.get('game_name')}#{a.get('tag_line')}",
            "champion": a.get("champion_name"),
            "enemies": a.get("enemy_champions", []),
            "created_at": a.get("created_at"),
        }
        for a in analyses
    ]
