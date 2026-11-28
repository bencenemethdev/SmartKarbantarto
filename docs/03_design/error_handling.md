# Error Handling

## Kategóriák

- **VALIDATION_ERROR** – Pydantic vagy üzleti validáció (422/400)
- **UNAUTHORIZED** – Hiányzó/érvénytelen token (401)
- **FORBIDDEN** – Rossz szerepkör vagy nem saját jegy (403)
- **NOT_FOUND** – Ismeretlen erőforrás (404)
- **TICKET_ALREADY_RESOLVED** – Dupla lezárás (409)
- **AI_NOT_CONFIGURED** – A Gemini-kulcs hiányzik (503)
- **EMBEDDING_UNAVAILABLE / AI_UNAVAILABLE** – A külső AI-szolgáltatás nem érhető el (503)
- **INTERNAL_ERROR** – Váratlan szerverhiba; részletek csak a szervernaplóban (500)

## Error object

```json
{"error": {"code": "FORBIDDEN", "message": "Nincs jogosultság.", "field": null}}
```

## User-facing elvek

- Magyar, érthető üzenetek
- Mit tegyen a user (pl. jelentkezzen be)
- Nincs stack trace a kliens felé

## Retry

- E-mail küldés: 1 próba, status failed naplózva
- AI: azonnali fallback szabályokra, nincs user retry

## Logolás

Strukturált JSON log; PII nem kerül logba.
