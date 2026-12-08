import json

import httpx
import pytest

from rift_mcp.client import MISSING_CREDENTIALS, ApiError, RiftApi
from rift_mcp.config import Settings, load_settings

SETTINGS = Settings(api_url="http://api.test", email="agent@example.com", password="geslo-123")


class FakeBackend:
    def __init__(self, routes):
        self.routes = routes
        self.requests: list[httpx.Request] = []
        self.logins = 0

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.url.path == "/auth/login":
            self.logins += 1
            return httpx.Response(200, json={"access_token": f"zeton-{self.logins}"})
        handler = self.routes[(request.method, request.url.path)]
        return handler(request) if callable(handler) else handler


def api_with(routes, settings=SETTINGS):
    backend = FakeBackend(routes)
    return RiftApi(settings, transport=httpx.MockTransport(backend)), backend


def test_nastavitve_iz_okolja():
    settings = load_settings({"RIFT_API_URL": "https://api.example/", "RIFT_AGENT_EMAIL": "a@b.c"})

    assert settings.api_url == "https://api.example"
    assert settings.email == "a@b.c" and settings.password is None
    assert load_settings({}).api_url == "http://localhost:8989"


async def test_prijava_se_izvede_enkrat_in_zeton_se_poslje():
    api, backend = api_with({("GET", "/analyses"): httpx.Response(200, json=[])})

    await api.list_analyses()
    await api.list_analyses()

    assert backend.logins == 1
    assert backend.requests[-1].headers["Authorization"] == "Bearer zeton-1"


async def test_ob_poteku_zetona_se_agent_prijavi_znova():
    calls = {"n": 0}

    def me(request):
        calls["n"] += 1
        return httpx.Response(401 if calls["n"] == 1 else 200, json={"id": 1})

    api, backend = api_with({("GET", "/auth/me"): me})

    assert await api.me() == {"id": 1}
    assert backend.logins == 2


async def test_brez_poverilnic_vrne_jasno_napako():
    api, _ = api_with({}, Settings(api_url="http://api.test", email=None, password=None))

    with pytest.raises(ApiError) as error:
        await api.me()

    assert error.value.message == MISSING_CREDENTIALS


async def test_napaka_api_prenese_slovensko_sporocilo():
    api, _ = api_with(
        {
            ("GET", "/analyses/x/plan"): httpx.Response(
                409, json={"detail": "Analiza še ni končana."}
            )
        }
    )

    with pytest.raises(ApiError) as error:
        await api.game_plan("x")

    assert (error.value.status, error.value.message) == (409, "Analiza še ni končana.")


async def test_napaka_validacije_zdruzi_sporocila():
    detail = [{"msg": "Value error, Oznaka mora imeti 3–5 črk ali številk."}]
    api, _ = api_with({("POST", "/analyses"): httpx.Response(422, json={"detail": detail})})

    with pytest.raises(ApiError) as error:
        await api.start_analysis("Luka#E", "eun1")

    assert error.value.message == "Oznaka mora imeti 3–5 črk ali številk."


async def test_cakanje_na_analizo_do_koncnega_stanja():
    statuses = iter(["capturing", "profiling", "completed"])
    api, backend = api_with(
        {("GET", "/analyses/a1"): lambda _: httpx.Response(200, json={"status": next(statuses)})}
    )

    result = await api.wait_for_analysis("a1", interval_s=0)

    assert result["status"] == "completed"
    assert len([r for r in backend.requests if r.url.path == "/analyses/a1"]) == 3


async def test_priporocilo_poslje_stanje_in_raven():
    api, backend = api_with(
        {("GET", "/analyses/a1/recommendation"): httpx.Response(200, json={"variants": []})}
    )

    await api.recommendation("a1", "behind", "beginner")

    assert backend.requests[-1].url.params == httpx.QueryParams(state="behind", level="beginner")


async def test_nastavitev_ravni_poslje_patch():
    api, backend = api_with(
        {("PATCH", "/auth/me"): httpx.Response(200, json={"explanation_level": "advanced"})}
    )

    await api.set_explanation_level("advanced")

    assert json.loads(backend.requests[-1].content) == {"explanation_level": "advanced"}


async def test_nedosegljiv_api_vrne_razumljivo_napako():
    def fail(request):
        raise httpx.ConnectError("zavrnjeno", request=request)

    api = RiftApi(SETTINGS, transport=httpx.MockTransport(fail))

    with pytest.raises(ApiError) as error:
        await api.me()

    assert error.value.status == 503 and "ni dosegljiv" in error.value.message
