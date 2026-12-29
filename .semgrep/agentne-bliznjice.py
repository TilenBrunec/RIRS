import abc
from abc import abstractmethod

import pytest


def preberi(pot):
    # ruleid: python-pogoltnjena-izjema
    try:
        return open(pot).read()
    except OSError:
        pass


def preberi_vse(poti):
    for pot in poti:
        # ruleid: python-pogoltnjena-izjema
        try:
            yield open(pot).read()
        except OSError:
            continue


def preberi_in_zapisi(poti, log):
    for pot in poti:
        # ok: python-pogoltnjena-izjema
        try:
            yield open(pot).read()
        except OSError:
            log.warning("preskočena %s", pot)
            continue


def preberi_z_napako(pot):
    # ok: python-pogoltnjena-izjema
    try:
        return open(pot).read()
    except OSError as exc:
        raise RuntimeError(pot) from exc


def izracunaj_build():
    # ruleid: python-nedokoncana-implementacija
    raise NotImplementedError


class Vmesnik(abc.ABC):
    @abstractmethod
    def izvedi(self):
        # ok: python-nedokoncana-implementacija
        raise NotImplementedError


# ruleid: python-preskocen-test
@pytest.mark.skip(reason="kasneje")
def test_build():
    assert izracunaj_build()


# ruleid: python-preskocen-test
def test_plan():
    pytest.skip("ne dela")


@pytest.fixture
def baza():
    # ok: python-preskocen-test
    pytest.skip("brez baze")
