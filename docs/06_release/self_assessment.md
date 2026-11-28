# Önértékelés – munkaváltozat

Ez a dokumentum nem végső pontozás. Az értékelési rubrikát és a témavezetői elvárásokat a leadás előtt egyeztetni kell.

| Terület | Jelenlegi bizonyíték | Nyitott feladat |
|---|---|---|
| Product & scope | Hat user story, UX-folyamatok, acceptance irányelvek | Valós lakói/szerelői visszajelzés és végső scope-jóváhagyás |
| Architektúra | FastAPI, PostgreSQL/pgvector, Compose, ADR-ek | Végső terhelési és deployment döntések |
| Engineering | API, RBAC, migrációk, seed, strukturált hibaobjektum | Outbox/retry és kiosztási versenyhelyzetek további hardeningje |
| Testing | 72 backend teszt sikeres a legutóbbi teljes lokális futásban; frontend lint/build és Ruff pass | GitHub Actions futás, Playwright E2E, deprecation warningok rendezése |
| Security/privacy | JWT, production secret/CORS validáció, privacy figyelmeztetés, threat model | Rate limiting, adatmegőrzési döntés, production secret management |
| AI/RAG | Valódi embedding útvonal, forrásos chat; 5 szintetikus kérdésen Hit@1/Hit@k/MRR=1.0 | Valós, anonimizált korpusz, nagyobb kiértékelési készlet és manuális válaszpontozás |

**Nem igazolt állítás:** élő Gemini-provider, valós felhasználói relevancia és GitHub CI zöld futása. Ezekről eredmény csak tényleges ellenőrzés után írható a leadandó végleges változatába.
