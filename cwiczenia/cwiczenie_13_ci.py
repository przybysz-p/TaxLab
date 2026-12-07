"""ZARZĄDZANIE JAKOŚCIĄ — Ćwiczenie 13: CI i GitHub Actions (TaxLab)

PRACUJ WE WŁASNEJ KOPII REPOZYTORIUM, NIE W GŁÓWNYM REPO PROWADZĄCEGO.

Cel: zobaczyć, że to commit/pull request uruchamia automatyczny zestaw testów.
Nie potrzebujemy UI, serwera Uvicorn ani bazy SQLite.

START (w katalogu TaxLab):
    py -m pip install -r requirements.txt -r requirements-optional.txt
    py -m pytest tests/test_13_ci_ryczalt.py -v

ZADANIE A — rozpoznaj zielone CI:
1. Znajdź w repo .github/workflows/tests.yml oraz tests/test_13_ci_ryczalt.py.
2. W swoim repo utwórz nową gałąź: git switch -c feature/ci13-ryczalt
3. Dodaj do tests/test_13_ci_ryczalt.py własny, zielony test:
   dla 100 zł i profilu "programista" oczekuj Decimal("12.00").
4. Upewnij się, że test przechodzi lokalnie; wykonaj commit nowego testu.
5. Wypchnij gałąź i otwórz Pull Request -> main.
6. W PR otwórz zakładkę Checks i wskaż: trigger, runner, komendę pytest.

ZADANIE B — celowa regresja i naprawa (WYŁĄCZNIE we własnej gałęzi):
1. W taxlab/ryczalt_zawody_demo.py zmień demonstracyjną stawkę
   dla programisty z Decimal("0.12") na Decimal("0.13").
2. NIE zmieniaj testu. Uruchom pytest lokalnie -> oczekiwany FAIL.
3. Commit i push -> obserwuj czerwony wynik GitHub Actions.
4. Otwórz logi. Znajdź Expected / Actual dla 20000 zł.
5. Cofnij zmianę stawki do Decimal("0.12"), wykonaj nowy commit i push.
6. Sprawdź zielony wynik workflow, ale nie merge'uj bez review.

ZADANIE C — samodzielne rozszerzenie (opcjonalne):
1. Dodaj do słownika nową FIKCYJNĄ kategorię "analityk" ze stawką 0.10.
2. Dodaj nowy test 1000 zł -> 100.00 zł, uruchom i pokaż CI.
3. W opisie PR podaj, co dodałeś, i jakie testy to weryfikują.

PYTANIA DO ODPOWIEDZI:
- Kiedy startuje test: po zapisie pliku czy po push / PR?
- Co oznacza FAILED, a co SKIPPED?
- Czy zielony CI automatycznie wdraża TaxLab na serwer? (Nie.)
- Kto decyduje o merge i na jakiej podstawie?

------------------------------------------------------------
ZAKOMENTOWANE ROZWIĄZANIA / PODPOWIEDZI (do samodzielnej weryfikacji)
------------------------------------------------------------
# A: Poniższy test dopisz do tests/test_13_ci_ryczalt.py:
#    def test_maly_przychod_programisty():
#        assert ryczalt_demo("100", "programista") == Decimal("12.00")
#    Po push otwórz repo -> Actions -> workflow Python tests -> job test.
#    Najpierw checkout, potem setup-python, instalacja zależności i pytest.
# B: Zmieniona stawka 0.13 dla 20000 daje 2600.00 zamiast 2400.00.
#    Test jest czerwony, ponieważ istniejąca asercja chroni znaną regułę.
#    Naprawa: przywrócić Decimal("0.12"), nie 'poprawiać' testu na 2600.
# C: STAWKI_DEMO["analityk"] = Decimal("0.10")
#    def test_analityk():
#        assert ryczalt_demo("1000", "analityk") == Decimal("100.00")
# UWAGA: jeśli biznes naprawdę zmienia stawkę, należy najpierw zmienić
# wymaganie, świadomie zaktualizować testy i przejść review.

"""
