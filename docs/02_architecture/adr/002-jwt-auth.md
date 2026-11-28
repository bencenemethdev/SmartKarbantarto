# ADR-002: JWT auth

**Státusz:** Accepted  
**Dátum:** 2026-06-20

## Context

REST API stateless autentikáció web klienshez.

## Decision

JWT Bearer token, role claim (REPORTER, TECHNICIAN, ADMIN).

## Alternatívák

- Session cookie: bonyolultabb CORS
- OAuth2 provider: túl nagy scope MVP-hez

## Következmények

+ Egyszerű SPA integráció  
- Token visszavonás nincs (MVP elfogadható)

## Verification

test_auth.py – login, invalid token, role check.
