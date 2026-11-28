# Test Report

**Utolsó teljes helyi futás:** 2026-11-28, PostgreSQL 16 + pgvector mellett  
**Eredmény:** 72 passed, 0 skipped, 23 warnings

## Ellenőrzési kapuk

| Ellenőrzés | Eredmény |
|---|---|
| Backend unit + integrációs suite | 72 teszt sikeres |
| Ruff | Minden ellenőrzés sikeres |
| Frontend TypeScript lint | Sikeres |
| Frontend production build | Sikeres |
| Docker Compose konfiguráció | Érvényes |
| Élő PostgreSQL health check | `ok` |
| Élő frontend HTTP | 200 |
| Demo admin belépés | Sikeres |
| RAG kulcs nélküli viselkedés | HTTP 503 `AI_NOT_CONFIGURED` |

## Futtatás

```powershell
$env:TEST_DATABASE_URL = 'postgresql+asyncpg://smartcare:smartcare@localhost:5432/smartcare_test'
python -m pytest -q
```

## Figyelmeztetések és korlátok

- 23 deprecation warning maradt: az egyedi `pytest-asyncio` event loop fixture és a `python-jose` UTC-kezelése miatt.
- Élő Gemini smoke test sikeres: 768 dimenziós embedding, egy magyar chatválasz és forrásjegy visszaadása.
- A szintetikus, öt kérdéses demo gold set eredménye Hit@1=1.0, Hit@k=1.0, MRR=1.0; ez nem valós korpuszon mért szakdolgozati eredmény.
- Valós, anonimizált karbantartási korpusszal és manuális válaszértékeléssel további mérés szükséges.
- A GitHub Actions workflow fájl elkészült, GitHubon futó CI-eredmény még nincs.
- Böngészőszintű Playwright E2E nincs.
