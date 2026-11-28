# ADR-001: FastAPI + PostgreSQL + pgvector

**Státusz:** Accepted  
**Dátum:** 2026-06-20

## Context

Jegykezelő rendszer relációs adatokkal és vektor kereséssel a hasonló esetekhez.

## Decision

Python FastAPI backend PostgreSQL 16-tal és pgvector extensionnel.

## Alternatívák

- Node.js + Express: kevesebb beépített OpenAPI
- Külön Pinecone/Qdrant: extra infra
- SQLite: nincs pgvector production-ready támogatás

## Következmények

+ Egy adatbázis, egyszerű deploy  
+ Alembic migrációk  
- pgvector extension szükséges

## Verification

Docker Compose postgres image pgvector-rel; integrációs tesztek zöldek.
