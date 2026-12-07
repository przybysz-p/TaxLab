"""Dydaktyczny przykład do ćwiczenia CI 13: niezależny od API i UI.

UWAGA: stawki są wybrane na potrzeby ćwiczeń, a nie do rozliczeń podatkowych.
W rzeczywistym świecie zasady zależą od klasyfikacji świadczonych usług,
aktualnych przepisów i indywidualnej sytuacji podatnika.
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

# Dwa fikcyjne profile zawodowe; wartości przyjęte do demonstracji testów.
STAWKI_DEMO = {
    "programista": Decimal("0.12"),
    "lekarz": Decimal("0.14"),
}


def ryczalt_demo(przychod, zawod: str) -> Decimal:
    """Zwraca przychód * przykładowa stawka, zaokrąglony do 2 groszy.

    Cel dydaktyczny: zmianę jednego warunku/stawki wykrywa test CI.
    Nie uwzględnia składek, ulg, limitów ani przepisów podatkowych.
    """
    if not isinstance(zawod, str):
        raise TypeError("Zawód musi być napisem")
    klucz = zawod.strip().lower()
    if klucz not in STAWKI_DEMO:
        raise ValueError("Nieznany zawód demonstracyjny")
    try:
        wartosc = Decimal(str(przychod))
    except (InvalidOperation, ValueError):
        raise ValueError("Niepoprawna kwota przychodu") from None
    if not wartosc.is_finite() or wartosc < 0:
        raise ValueError("Przychód musi być nieujemną, skończoną liczbą")
    return (wartosc * STAWKI_DEMO[klucz]).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
