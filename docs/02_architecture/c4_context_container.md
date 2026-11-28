# C4 Context + Container

## Context diagram

```mermaid
flowchart TB
    Reporter[Lako_bejelento]
    Technician[Szerelo]
    Admin[Admin]
    System[SmartKarbantarto]
    Gemini[Gemini_API]
    SMTP[SMTP_Mailpit]

    Reporter -->|Web_UI| System
    Technician -->|Web_UI| System
    Admin -->|Web_UI| System
    System -->|Classify_Embed| Gemini
    System -->|Email| SMTP
```

## Container diagram

```mermaid
flowchart TB
    subgraph client [Client]
        Web[React_Vite_UI]
    end
    subgraph server [Server]
        API[FastAPI_Backend]
        DB[(PostgreSQL_pgvector)]
        Mail[Mailpit_SMTP]
    end
    Gemini[Gemini_API]

    Web -->|HTTPS_JSON| API
    API -->|SQL| DB
    API -->|SMTP| Mail
    API -->|HTTPS| Gemini
```

## Komponensek (backend)

| Komponens | Felelősség |
|-----------|------------|
| `api/routes` | HTTP végpontok, auth |
| `services/ticket_service` | Üzleti logika, orchestration |
| `services` AI/Assignment/Notification | Osztályozás, kiosztás, e-mail |
| `infra/models` | SQLAlchemy entitások |
| `infra/database` | DB kapcsolat |

## Deployment view

Lokál: Docker Compose (db, mailpit, api, web). CI: GitHub Actions + PostgreSQL service container.
