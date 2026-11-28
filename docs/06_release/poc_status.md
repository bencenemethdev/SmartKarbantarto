# Projektállapot

**Ellenőrzés dátuma:** 2026-11-28

## Ellenőrzött állapot

- Docker Compose stack PostgreSQL/pgvector, Mailpit, API és web szolgáltatásokkal.
- Az API migrálja az adatbázist, majd idempotens demo adatokat tölt be.
- Bejelentkezés/RBAC, jegykezelés, automatikus kiosztás, lezárás és e-mail értesítés.
- Hitelesített, forrásokat megjelenítő RAG-chat lezárt jegyekhez.
- Production módban kötelező erős JWT titok és explicit CORS origin.
- Teljes lokális backend teszt, frontend build és Ruff ellenőrzés sikeres.

## Még szükséges külső ellenőrzések

- A GitHub Actions CI workflow hozzá lett adva, de GitHubon még nem futott le.
- Gemini API-kulcs nincs konfigurálva, ezért élő provider-hívás és valós RAG relevanciaeredmény még nincs.
- Valós, anonimizált karbantartási korpusszal újra kell indexelni és kiértékelni a retrievalt.
- Böngészőszintű Playwright E2E és production telepítés még nincs.

## Helyi indítás

```powershell
powershell -ExecutionPolicy Bypass -File .\start-poc.ps1
```

Részletek: [README.md](../../README.md), RAG beállítás és mérés: [assistant-rag.md](../assistant-rag.md).
