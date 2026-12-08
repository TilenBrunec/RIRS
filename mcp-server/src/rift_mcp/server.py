from collections.abc import Awaitable
from typing import Annotated, Any, Literal, Protocol
from uuid import UUID

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from rift_mcp.client import ApiError
from rift_mcp.resources import DATA_MODEL, PLATFORMS
from rift_mcp.summaries import summarize_analysis, summarize_list

RiotId = Annotated[
    str,
    Field(
        pattern=r"^[^#]{3,16}#[A-Za-z0-9]{3,5}$",
        description="Riot ID igralca v obliki ime#oznaka, npr. Luka#EUNE.",
    ),
]
Platform = Annotated[
    Literal["eun1", "euw1", "tr1", "ru", "na1", "br1", "la1", "la2", "kr", "jp1"],
    Field(description="Riot platforma (regija), npr. eun1 za EUNE. Seznam: vir rift://platforme."),
]
AnalysisId = Annotated[UUID, Field(description="UUID analize, ki ga vrne start_analysis.")]
Level = Annotated[
    Literal["beginner", "intermediate", "advanced"],
    Field(description="Raven razlage: beginner, intermediate ali advanced."),
]
GameState = Annotated[
    Literal["ahead", "even", "behind"],
    Field(description="Stanje igre za igralca: ahead (vodi), even ali behind (zaostaja)."),
]

INSTRUCTIONS = (
    "Orodja za aplikacijo RIFT_HELP (taktični pomočnik za League of Legends). Najprej zaženi "
    "analizo s start_analysis, nato z vrnjenim id uporabi get_game_plan in "
    "get_build_recommendation. Opis podatkov je v viru rift://podatkovni-model."
)


class Api(Protocol):
    async def start_analysis(self, riot_id: str, platform: str) -> dict[str, Any]: ...
    async def get_analysis(self, analysis_id: str) -> dict[str, Any]: ...
    async def wait_for_analysis(self, analysis_id: str) -> dict[str, Any]: ...
    async def list_analyses(self) -> list[dict[str, Any]]: ...
    async def delete_analysis(self, analysis_id: str) -> None: ...
    async def game_plan(self, analysis_id: str) -> dict[str, Any]: ...
    async def recommendation(self, analysis_id: str, state: str, level: str) -> dict[str, Any]: ...
    async def me(self) -> dict[str, Any]: ...
    async def set_explanation_level(self, level: str) -> dict[str, Any]: ...


async def _call[T](call: Awaitable[T]) -> T:
    try:
        return await call
    except ApiError as exc:
        raise ToolError(exc.message) from exc


READ = ToolAnnotations(read_only_hint=True, open_world_hint=False)


def create_server(api: Api) -> MCPServer:
    server = MCPServer("rift-help", instructions=INSTRUCTIONS)

    @server.tool(
        description=(
            "Zažene analizo aktivne tekme za igralca (Riot ID in platforma) in počaka, da se "
            "konča (do ~45 s). Vrne povzetek: udeležence, nasprotno sestavo, matchup in vir "
            "builda. Če igralec ni v tekmi, je status not_in_game."
        ),
        annotations=ToolAnnotations(
            read_only_hint=False, destructive_hint=False, idempotent_hint=False
        ),
    )
    async def start_analysis(riot_id: RiotId, platform: Platform) -> dict[str, Any]:
        started = await _call(api.start_analysis(riot_id, platform))
        finished = await _call(api.wait_for_analysis(started["id"]))
        return summarize_analysis(finished)

    @server.tool(
        description=(
            "Vrne povzetek obstoječe analize po njenem id (stanje, ekipi, grožnje, matchup)."
        ),
        annotations=READ,
    )
    async def get_analysis(analysis_id: AnalysisId) -> dict[str, Any]:
        return summarize_analysis(await _call(api.get_analysis(str(analysis_id))))

    @server.tool(
        description=(
            "Seznam analiz računa agenta, najnovejše najprej (id, igralec, šampion, stanje)."
        ),
        annotations=READ,
    )
    async def list_my_analyses() -> list[dict[str, Any]]:
        return summarize_list(await _call(api.list_analyses()))

    @server.tool(
        description=(
            "Načrt igre po fazah (US-08) za končano analizo: okno moči ekipe ter točke za "
            "linijsko fazo, sredino in pozno igro z razlogi."
        ),
        annotations=READ,
    )
    async def get_game_plan(analysis_id: AnalysisId) -> dict[str, Any]:
        return await _call(api.game_plan(str(analysis_id)))

    @server.tool(
        description=(
            "Priporočilo builda (US-04) za končano analizo, prilagojeno stanju igre in ravni "
            "razlage (US-13): variante z runami, predmeti, razlogi in pri ravni advanced še "
            "pogoji za situacijske predmete."
        ),
        annotations=READ,
    )
    async def get_build_recommendation(
        analysis_id: AnalysisId,
        game_state: GameState = "even",
        level: Level = "intermediate",
    ) -> dict[str, Any]:
        return await _call(api.recommendation(str(analysis_id), game_state, level))

    @server.tool(
        description=(
            "Nastavi raven razlage (US-13) v profilu računa agenta. Vrne posodobljen profil."
        ),
        annotations=ToolAnnotations(
            read_only_hint=False, destructive_hint=False, idempotent_hint=True
        ),
    )
    async def set_explanation_level(level: Level) -> dict[str, Any]:
        return await _call(api.set_explanation_level(level))

    @server.tool(
        description=(
            "Trajno izbriše analizo računa agenta. Tuje ali neobstoječe analize vrnejo napako."
        ),
        annotations=ToolAnnotations(
            read_only_hint=False, destructive_hint=True, idempotent_hint=True
        ),
    )
    async def delete_analysis(analysis_id: AnalysisId) -> dict[str, Any]:
        await _call(api.delete_analysis(str(analysis_id)))
        return {"deleted": str(analysis_id)}

    @server.resource(
        "rift://podatkovni-model",
        name="podatkovni-model",
        title="Podatkovni model RIFT_HELP",
        description="Struktura analize, uporabnika in baze znanja ter stanja analize.",
        mime_type="text/markdown",
    )
    def data_model() -> str:
        return DATA_MODEL

    @server.resource(
        "rift://platforme",
        name="platforme",
        title="Platforme in preizkusni igralci",
        description="Veljavne Riot platforme in preizkusni igralci za način brez Riot ključa.",
        mime_type="text/markdown",
    )
    def platforms() -> str:
        return PLATFORMS

    @server.resource(
        "rift://profil",
        name="profil",
        title="Profil računa agenta",
        description="Trenutni profil agenta v aplikaciji (e-pošta, vloga, raven razlage).",
        mime_type="application/json",
    )
    async def profile() -> dict[str, Any]:
        try:
            return await api.me()
        except ApiError as exc:
            return {"error": exc.message}

    @server.prompt(
        name="priprava_na_tekmo",
        title="Priprava na tekmo",
        description="Navodilo agentu: analiza tekme, načrt igre in build v enem povzetku.",
    )
    def match_prep(riot_id: str, platform: str = "eun1") -> str:
        return (
            f"Za igralca {riot_id} na platformi {platform} zaženi analizo (start_analysis). "
            "Če je status completed, pokliči get_game_plan in get_build_recommendation z istim "
            "id ter pripravi kratek povzetek v slovenščini: glavne grožnje nasprotnikov, "
            "upravljanje vala, objektivi in prvi trije predmeti z razlogi."
        )

    return server
