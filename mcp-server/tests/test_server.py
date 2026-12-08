import json

import pytest
from mcp import Client

from rift_mcp.client import ApiError
from rift_mcp.resources import DATA_MODEL
from rift_mcp.server import create_server

ANALYSIS_ID = "f212e5a4-48bb-4829-9eec-91c33333b2a3"

ANALYSIS = {
    "id": ANALYSIS_ID,
    "status": "completed",
    "error": None,
    "game_name": "Luka",
    "tag_line": "EUNE",
    "platform": "eun1",
    "participants": [
        {"riot_id": "Luka#EUNE", "team_id": 100, "champion_name": "Jinx", "is_target": True},
        {"riot_id": "Eva#EUNE", "team_id": 200, "champion_name": "Vi", "is_target": False},
    ],
    "enemy_comp": {
        "damage": {"physical": 80, "magic": 20},
        "threats": [
            {"key": "engage", "label": "Engage", "level": "high", "champions": ["Vi"], "score": 6}
        ],
    },
    "matchup": {
        "role": "BOTTOM",
        "opponent": {"id": 51, "name": "Caitlyn"},
        "windows": [],
        "tips": [],
    },
    "recommendation": {
        "label": "Priporočilo na podlagi pravil",
        "variants": [{"label": "Standardna"}],
    },
}


class FakeApi:
    def __init__(self):
        self.calls: list[tuple] = []

    async def start_analysis(self, riot_id, platform):
        self.calls.append(("start", riot_id, platform))
        return {"id": ANALYSIS_ID, "status": "pending"}

    async def wait_for_analysis(self, analysis_id):
        self.calls.append(("wait", analysis_id))
        return ANALYSIS

    async def get_analysis(self, analysis_id):
        return ANALYSIS

    async def list_analyses(self):
        return [{"id": ANALYSIS_ID, "status": "completed", "game_name": "Luka", "tag_line": "EUNE"}]

    async def delete_analysis(self, analysis_id):
        self.calls.append(("delete", analysis_id))

    async def game_plan(self, analysis_id):
        raise ApiError(409, "Analiza še ni končana ali nima tekme.")

    async def recommendation(self, analysis_id, state, level):
        self.calls.append(("recommendation", analysis_id, state, level))
        return {"explanation_level": level, "variants": []}

    async def me(self):
        return {"email": "agent@example.com", "explanation_level": "intermediate"}

    async def set_explanation_level(self, level):
        self.calls.append(("level", level))
        return {"explanation_level": level}


@pytest.fixture
def api():
    return FakeApi()


def connect(api):
    return Client(create_server(api))


def payload(result):
    if result.structured_content is not None:
        content = result.structured_content
        return content.get("result", content)
    return json.loads(result.content[0].text)


async def test_streznik_ima_orodja_za_branje_in_pisanje_z_opisi(api):
    async with connect(api) as client:
        tools = {tool.name: tool for tool in (await client.list_tools()).tools}

        assert {
            "start_analysis",
            "get_analysis",
            "list_my_analyses",
            "get_game_plan",
            "get_build_recommendation",
            "set_explanation_level",
            "delete_analysis",
        } <= set(tools)
        assert all(tool.description for tool in tools.values())
        assert tools["get_game_plan"].annotations.read_only_hint is True
        assert tools["start_analysis"].annotations.read_only_hint is False
        assert tools["delete_analysis"].annotations.destructive_hint is True


async def test_shema_vhodnih_podatkov_opisuje_argumente(api):
    async with connect(api) as client:
        tools = {tool.name: tool for tool in (await client.list_tools()).tools}
        schema = tools["start_analysis"].input_schema

        assert schema["required"] == ["riot_id", "platform"]
        assert "pattern" in schema["properties"]["riot_id"]
        assert "eun1" in json.dumps(schema["properties"]["platform"])


async def test_zagon_analize_pocaka_na_rezultat_in_vrne_povzetek(api):
    async with connect(api) as client:
        result = await client.call_tool(
            "start_analysis", {"riot_id": "Luka#EUNE", "platform": "eun1"}
        )

        assert not result.is_error
        summary = payload(result)
        assert summary["status"] == "completed" and summary["champion"] == "Jinx"
        assert summary["enemy_comp"]["threats"][0]["champions"] == ["Vi"]
        assert summary["matchup"]["opponent"] == "Caitlyn"
        assert api.calls[:2] == [("start", "Luka#EUNE", "eun1"), ("wait", ANALYSIS_ID)]


@pytest.mark.parametrize(
    "arguments",
    [
        {"riot_id": "Luka", "platform": "eun1"},
        {"riot_id": "Luka#E", "platform": "eun1"},
        {"riot_id": "Luka#EUNE", "platform": "mars"},
    ],
)
async def test_neveljaven_vnos_je_zavrnjen_pred_klicem_api(api, arguments):
    async with connect(api) as client:
        result = await client.call_tool("start_analysis", arguments)

        assert result.is_error
        assert api.calls == []


async def test_neveljaven_id_analize_je_zavrnjen(api):
    async with connect(api) as client:
        result = await client.call_tool("get_game_plan", {"analysis_id": "ni-uuid"})

        assert result.is_error


async def test_napaka_api_se_vrne_kot_napaka_orodja(api):
    async with connect(api) as client:
        result = await client.call_tool("get_game_plan", {"analysis_id": ANALYSIS_ID})

        assert result.is_error
        assert "Analiza še ni končana" in result.content[0].text


async def test_priporocilo_s_stanjem_in_ravnjo(api):
    async with connect(api) as client:
        result = await client.call_tool(
            "get_build_recommendation",
            {"analysis_id": ANALYSIS_ID, "game_state": "behind", "level": "beginner"},
        )

        assert payload(result)["explanation_level"] == "beginner"
        assert api.calls[-1] == ("recommendation", ANALYSIS_ID, "behind", "beginner")


async def test_neznana_raven_je_zavrnjena(api):
    async with connect(api) as client:
        result = await client.call_tool("set_explanation_level", {"level": "strokovnjak"})

        assert result.is_error and api.calls == []


async def test_nastavitev_ravni_in_brisanje_analize(api):
    async with connect(api) as client:
        level = await client.call_tool("set_explanation_level", {"level": "advanced"})
        deleted = await client.call_tool("delete_analysis", {"analysis_id": ANALYSIS_ID})

        assert payload(level)["explanation_level"] == "advanced"
        assert payload(deleted) == {"deleted": ANALYSIS_ID}
        assert ("delete", ANALYSIS_ID) in api.calls


async def test_viri_podatkovni_model_platforme_in_profil(api):
    async with connect(api) as client:
        uris = {str(r.uri) for r in (await client.list_resources()).resources}
        model = await client.read_resource("rift://podatkovni-model")
        profile = await client.read_resource("rift://profil")

        assert {"rift://podatkovni-model", "rift://platforme", "rift://profil"} <= uris
        assert model.contents[0].text == DATA_MODEL
        assert json.loads(profile.contents[0].text)["email"] == "agent@example.com"


async def test_poziv_za_pripravo_na_tekmo(api):
    async with connect(api) as client:
        prompt = await client.get_prompt("priprava_na_tekmo", {"riot_id": "Luka#EUNE"})

        assert "start_analysis" in prompt.messages[0].content.text
