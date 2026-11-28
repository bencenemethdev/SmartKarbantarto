# ADR-006: Docker Compose lokál deploy

**Státusz:** Accepted  
**Dátum:** 2026-06-20

## Context

15 perces quickstart követelmény.

## Decision

docker compose up – db, mailpit, api, web egy parancsban.

## Alternatívák

- Külön telepítés: hosszabb onboarding
- Kubernetes: túlzás MVP-hez

## Verification

README quickstart; health endpoint 200.
