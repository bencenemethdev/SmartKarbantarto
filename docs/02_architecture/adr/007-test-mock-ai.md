# ADR-007: Mock AI teszt stratégia

**Státusz:** Accepted  
**Dátum:** 2026-06-20

## Context

CI nem függhet Gemini API-tól.

## Decision

AI_CLASSIFICATION_ENABLED=false CI-ban; szabály alapú fallback; embedding hash fallback.

## Alternatívák

- VCR recording: bonyolultabb
- Skip AI tesztek: kevesebb lefedettség

## Verification

GitHub Actions zöld API kulcs nélkül.
