import asyncio
from typing import Any

import httpx

from rift_mcp.config import Settings

FINAL_STATUSES = {"completed", "not_in_game", "failed"}
MISSING_CREDENTIALS = (
    "Manjkata okoljski spremenljivki RIFT_AGENT_EMAIL in RIFT_AGENT_PASSWORD "
    "(račun agenta v aplikaciji RIFT_HELP)."
)


class ApiError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


def _detail(body: Any, status: int) -> str:
    detail = body.get("detail") if isinstance(body, dict) else None
    if isinstance(detail, str):
        return detail
    if isinstance(detail, list) and detail:
        messages = [str(issue.get("msg", "")).removeprefix("Value error, ") for issue in detail]
        return " ".join(m for m in messages if m)
    return f"Zahteva na API RIFT_HELP ni uspela ({status})."


class RiftApi:
    def __init__(self, settings: Settings, transport: httpx.AsyncBaseTransport | None = None):
        self.settings = settings
        self._http = httpx.AsyncClient(
            base_url=settings.api_url, timeout=settings.timeout_s, transport=transport
        )
        self._token: str | None = None
        self._login_lock = asyncio.Lock()

    async def aclose(self) -> None:
        await self._http.aclose()

    async def _login(self) -> None:
        if not self.settings.email or not self.settings.password:
            raise ApiError(401, MISSING_CREDENTIALS)
        response = await self._http.post(
            "/auth/login",
            json={"email": self.settings.email, "password": self.settings.password},
        )
        if response.is_error:
            raise ApiError(response.status_code, _detail(_json(response), response.status_code))
        self._token = response.json()["access_token"]

    async def _send(
        self, method: str, path: str, json: Any = None, params: dict[str, Any] | None = None
    ) -> httpx.Response:
        headers = {"Authorization": f"Bearer {self._token}"} if self._token else {}
        return await self._http.request(method, path, json=json, params=params, headers=headers)

    async def request(
        self, method: str, path: str, json: Any = None, params: dict[str, Any] | None = None
    ) -> Any:
        try:
            async with self._login_lock:
                if self._token is None:
                    await self._login()
            response = await self._send(method, path, json, params)
            if response.status_code == 401:
                async with self._login_lock:
                    self._token = None
                    await self._login()
                response = await self._send(method, path, json, params)
        except httpx.TransportError as exc:
            raise ApiError(
                503, f"API RIFT_HELP na {self.settings.api_url} ni dosegljiv ({exc})."
            ) from exc
        if response.status_code == 204:
            return None
        body = _json(response)
        if response.is_error:
            raise ApiError(response.status_code, _detail(body, response.status_code))
        return body

    async def start_analysis(self, riot_id: str, platform: str) -> dict[str, Any]:
        return await self.request("POST", "/analyses", {"riot_id": riot_id, "platform": platform})

    async def get_analysis(self, analysis_id: str) -> dict[str, Any]:
        return await self.request("GET", f"/analyses/{analysis_id}")

    async def wait_for_analysis(
        self, analysis_id: str, timeout_s: float | None = None, interval_s: float = 1.0
    ) -> dict[str, Any]:
        loop = asyncio.get_running_loop()
        deadline = loop.time() + (timeout_s or self.settings.analysis_wait_s)
        while True:
            analysis = await self.get_analysis(analysis_id)
            if analysis["status"] in FINAL_STATUSES or loop.time() >= deadline:
                return analysis
            await asyncio.sleep(interval_s)

    async def list_analyses(self) -> list[dict[str, Any]]:
        return await self.request("GET", "/analyses")

    async def delete_analysis(self, analysis_id: str) -> None:
        await self.request("DELETE", f"/analyses/{analysis_id}")

    async def game_plan(self, analysis_id: str) -> dict[str, Any]:
        return await self.request("GET", f"/analyses/{analysis_id}/plan")

    async def recommendation(self, analysis_id: str, state: str, level: str) -> dict[str, Any]:
        return await self.request(
            "GET",
            f"/analyses/{analysis_id}/recommendation",
            params={"state": state, "level": level},
        )

    async def me(self) -> dict[str, Any]:
        return await self.request("GET", "/auth/me")

    async def set_explanation_level(self, level: str) -> dict[str, Any]:
        return await self.request("PATCH", "/auth/me", {"explanation_level": level})


def _json(response: httpx.Response) -> Any:
    try:
        return response.json()
    except ValueError:
        return None
