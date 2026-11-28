# Deploy Runbook

## Környezetek

- **local:** Docker Compose
- **CI:** GitHub Actions + postgres service

## Deploy lépések (local)

1. Windows alatt futtasd: `powershell -ExecutionPolicy Bypass -File .\start-poc.ps1`.
2. A szkript létrehozza a `.env` fájlt az `.env.example` alapján, majd migrál, seedel és elindítja a stacket.
3. Ellenőrzés: `http://localhost:8000/api/v1/health`, `http://localhost:5173`, `http://localhost:8025`.

## Migráció

Automatikus: api container `alembic upgrade head` + seed

Embedding modell vagy Gemini-kulcs beállítása után a meglévő megoldási jegyzetek frissítése: `docker compose exec api python -m app.scripts.reindex_embeddings`.

## Rollback

1. `docker compose down`
2. `git checkout <previous-tag>`
3. `docker compose up --build`

## Verziózás

Git tag: v0.1.0 (MVP), v1.0.0 (leadás)

## Incident 1: API 500

**Tünet:** /health database=error  
**Diagnózis:** `docker compose logs db api`  
**Mitigáció:** `docker compose restart db api`  
**Javítás:** DB connection string ellenőrzés

## Incident 2: E-mail nem megy

**Tünet:** notifications.status=failed  
**Diagnózis:** Mailpit fut-e (8025)  
**Mitigáció:** `docker compose restart mailpit`  
**Javítás:** SMTP_HOST/PORT ellenőrzés

## Incident 3: Asszisztens nem válaszol

**Tünet:** `AI_NOT_CONFIGURED` vagy `AI_UNAVAILABLE`.
**Diagnózis:** ellenőrizd a helyi `.env`-ben a `GEMINI_API_KEY`, `GEMINI_MODEL` és `GEMINI_EMBEDDING_MODEL` értéket; titkos kulcsot ne másolj logba vagy ticketbe.
**Javítás:** módosítás után `docker compose up -d --build api`, majd meglévő jegyzeteknél reindex.
