# ADR-008: Egységes error object

**Státusz:** Accepted  
**Dátum:** 2026-06-20

## Context

Konzisztens API hibák frontend és teszt számára.

## Decision

`{"error": {"code", "message", "field?"}}` minden 4xx/5xx válaszban.

## Verification

test_tickets_api.py invalid input és auth hibák.
