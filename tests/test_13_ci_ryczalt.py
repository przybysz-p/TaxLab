"""Ćwiczenie 13: bardzo szybkie testy jednostkowe uruchamiane przez CI."""
import pytest
from decimal import Decimal
from taxlab.ryczalt_zawody_demo import ryczalt_demo


def test_programista_przyklad():
    assert ryczalt_demo("20000", "programista") == Decimal("2400.00")


def test_lekarz_przyklad():
    assert ryczalt_demo("20000", "lekarz") == Decimal("2800.00")


def test_wielkosc_liter_i_biale_znaki():
    assert ryczalt_demo("100", "  PROGRAMISTA ") == Decimal("12.00")


def test_kwota_zero():
    assert ryczalt_demo("0", "lekarz") == Decimal("0.00")


@pytest.mark.parametrize("zawod", ["", "architekt", "nieznany"])
def test_nieznany_zawod(zawod):
    with pytest.raises(ValueError):
        ryczalt_demo("100", zawod)


def test_ujemny_przychod():
    with pytest.raises(ValueError):
        ryczalt_demo("-1", "programista")


def test_niepoprawna_kwota():
    with pytest.raises(ValueError):
        ryczalt_demo("abc", "programista")
