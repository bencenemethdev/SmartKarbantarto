# Test Strategy

## Piramis

- **Unit:** classify_with_rules, embedding-hibaállapot, production konfiguráció, RAG metrikák, password, assignment logika
- **Integration (~6):** DB + assignment, similar cases
- **API/E2E (~10):** auth, ticket CRUD, resolve, negative cases

## Mock stratégia

- CI: `AI_CLASSIFICATION_ENABLED=false`
- Gemini mock nélkül: szabály alapú osztályozás determinisztikus
- SMTP: Mailpit service CI-ban

## Quality gates

- ruff check
- pytest -v
- frontend tsc --noEmit

## Futtatás

```bash
cd backend && pytest tests/ -v
cd frontend && npm run lint
```

## Kritikus flow-k

1. Bejelentés → kiosztás → e-mail
2. Lezárás jegyzettel → embedding
3. Hasonló eset ajánlás
4. Asszisztens auth, releváns forrás visszaadása, kulcs nélküli hiba

Az élő Gemini-provider és a valós magyar lakóházi korpusz relevanciája nem része a kulcs nélküli CI tesztnek; ezeket külön, anonimizált adatokkal kell verifikálni.
