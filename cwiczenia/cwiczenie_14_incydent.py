"""Ćwiczenie 14 — incydent, SLI, logi i RCA w TaxLab.

Uruchom w katalogu głównym repo: py -m cwiczenia.cwiczenie_14_incydent
Nie potrzeba Locust ani Uvicorn. Używamy istniejącego create_app i TestClient
(ASGI w pamięci, bez prawdziwego serwera HTTP). Baza w katalogu tymczasowym.
Symulacja blokady trwa ok. 15 s, zgodnie z busy_timeout w consultations.py.
Nie zmieniamy logiki produkcyjnej ani istniejących skryptów test_13_locust*.
"""
import json
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from uuid import uuid4

from fastapi.testclient import TestClient
from taxlab.api import create_app
from taxlab.consultations import count_confirmed


def probe(client, phase, method, path, **kwargs):
    """Log pomiaru po stronie klienta; nie jest to traceback serwera."""
    started = perf_counter()
    event_id = uuid4().hex[:8]
    response = client.request(method, path, **kwargs)
    record = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "probe_id": event_id,
        "phase": phase,
        "method": method,
        "path": path,
        "status": response.status_code,
        "duration_ms": round((perf_counter() - started) * 1000, 1),
    }
    print(json.dumps(record, ensure_ascii=False), flush=True)
    return response, record


def reserve(client, phase, user, slot):
    return probe(client, phase, "POST", "/consultations",
                 headers={"X-User": user},
                 json={"accountant": "Anna", "slot": slot})


def main():
    records = []
    with TemporaryDirectory(prefix="taxlab_incydent_") as tmp:
        db = Path(tmp) / "incident.sqlite3"
        app = create_app(db)
        # False: nieobsłużony wyjątek w aplikacji ma być widoczny jako HTTP 500.
        with TestClient(app, raise_server_exceptions=False) as client:
            print("FAZA 1 — stan normalny", flush=True)
            first, event = reserve(client, "before", "Jan", "2030-05-14 10:00")
            records.append(event)
            conflict, event = reserve(client, "before", "Ewa", "2030-05-14 10:00")
            records.append(event)
            print("FAZA 2 — BEGIN IMMEDIATE; czekamy na nieudany zapis (~15 s)", flush=True)
            lock = sqlite3.connect(str(db), timeout=5)
            try:
                lock.execute("BEGIN IMMEDIATE")
                _, event = probe(client, "blocked", "GET", "/health")
                records.append(event)
                _, event = probe(client, "blocked", "GET", "/tax/scale?base=120001")
                records.append(event)
                blocked, event = reserve(client, "blocked", "Ola", "2030-05-14 11:00")
                records.append(event)
            finally:
                lock.rollback()
                lock.close()
            print("FAZA 3 — zwolniono blokadę, ponawiamy kontrolowany zapis", flush=True)
            recovered, event = reserve(client, "after", "Ola", "2030-05-14 11:00")
            records.append(event)
            # Bezpośrednio sprawdzamy regułę integralności, nie tylko status HTTP.
            print("Aktywne rezerwacje Anna/10:00:", count_confirmed(db, "Anna", "2030-05-14 10:00"))
            print("Aktywne rezerwacje Anna/11:00:", count_confirmed(db, "Anna", "2030-05-14 11:00"))
        posts = [r for r in records if r["method"] == "POST"]
        print("Kody POST:", dict(Counter(r["status"] for r in posts)))
        good = sum(r["status"] in (201, 409) for r in posts)
        print(f"SLI demonstracyjny: {good}/{len(posts)} = {100*good/len(posts):.1f}%")
        print("Oczekiwane kody: 201, 409, 500, 201; rzeczywiste:",
              [first.status_code, conflict.status_code, blocked.status_code, recovered.status_code])
        print("To cztery sztuczne próby, nie miesięczny SLI produkcji.")


# ZADANIE A: Zapisz wyniki przed blokadą, w trakcie i po jej zwolnieniu.
# 1. Które operacje odpowiadają 200, 201, 409, 500? Jak zmienia się czas POST?
# 2. Dlaczego health=200 nie dowodzi dostępności rezerwacji?
# 3. Zdefiniuj SLI dla czterech POST i przykładowy alert, rozróżnij 409 i 500.
# ZADANIE B: Przygotuj runbook, RCA, postmortem i PDCA dla tej demonstracji.
# 1. Co jest faktem, a co hipotezą dotyczącą prawdziwego wdrożenia?
# 2. Podaj korektę, działanie korygujące, właściciela, termin i miernik.
# 3. Jak sprawdzisz, czy po awarii zachowała się integralność SQLite?
#
# PRZYKŁADOWE ROZWIĄZANIA (dopiero po wykonaniu zadania):
# A: 201 = zapis; 409 = poprawna odmowa; 500 = nieoczekiwany błąd.
# GET /health i PIT nie zapisują do bazy; mogą działać w trakcie blokady.
# SLI: 3 poprawne biznesowo odpowiedzi / 4 POST = 75% (w tym 409).
# Przykładowy alert produkcyjny: >5% 5xx dla POST przez dwa okna 5 min,
# przy co najmniej 100 żądaniach na okno; próg do uzgodnienia z zespołem.
# B: wiemy, że demonstracja trzymała blokadę; nie przesądzamy przyczyny
# rzeczywistej awarii bez logów. Korekta: zwolnij kontrolowaną blokadę,
# sprawdź nowy zapis i dane. Działanie korygujące: ogranicz czas transakcji,
# obsłuż błąd busy/locked, przetestuj zachowanie oraz bezpieczne ponowienie
# z request_key. Owner: backend developer; termin: kolejna iteracja.
# Miernik: brak nieobsłużonego 500 przy kontrolowanej blokadzie po poprawce,
# brak duplikatów, czas odpowiedzi zgodny z uzgodnionym limitem.
# PDCA: plan kontroli -> implementacja -> powtórzenie scenariusza -> standard.
# count_confirmed dla każdego slotu powinno wynosić 1, nie 2.

if __name__ == "__main__":
    main()
