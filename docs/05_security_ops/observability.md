# Observability

## Logging

JSON formátum: level, logger, message  
Request middleware: path, method, request_id header

## Healthcheck

`GET /api/v1/health` → `{status, database, version}`

## Metrikák (definíció)

1. **ticket_created_total** – létrehozott jegyek száma
2. **ticket_resolved_total** – lezárt jegyek
3. **assignment_failure_total** – NEW maradt kiosztás nélkül

(MVP: SQL lekérdezés; nincs Prometheus dashboard)

## Log minta

```json
{"level":"INFO","logger":"app.api.deps","message":"request_started path=/api/v1/tickets method=POST request_id=abc-123"}
```

## PII szabály

Email és jelszó nem logolódik.

## Debugging

- API log: `docker compose logs api`
- Mailpit UI: http://localhost:8025
