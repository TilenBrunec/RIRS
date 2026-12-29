from unittest.mock import Mock

from app.api.routes.riot_accounts import fixture_client_of
from app.riot.client import LiveRiotClient
from app.riot.demo_client import DemoRiotClient
from app.riot.fixture_client import FixtureRiotClient


def test_simulacija_ikone_je_na_voljo_za_fixtures_ovit_v_demo_klient():
    fixtures = FixtureRiotClient()
    assert fixture_client_of(DemoRiotClient(fixtures, delay_s=0)) is fixtures


def test_simulacija_ikone_je_na_voljo_za_neovit_fixtures_klient():
    fixtures = FixtureRiotClient()
    assert fixture_client_of(fixtures) is fixtures


def test_simulacija_ikone_ni_na_voljo_za_pravi_riot_api():
    live = Mock(spec=LiveRiotClient)
    assert fixture_client_of(DemoRiotClient(live, delay_s=0)) is None
    assert fixture_client_of(live) is None
