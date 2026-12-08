import logging

from rift_mcp.client import RiftApi
from rift_mcp.config import load_settings
from rift_mcp.server import create_server


def main() -> None:
    logging.getLogger("httpx").setLevel(logging.WARNING)
    create_server(RiftApi(load_settings())).run("stdio")
