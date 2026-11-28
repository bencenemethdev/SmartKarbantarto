# AI Manifest

## Eszközök

| Eszköz | Verzió | Használat |
|--------|--------|-----------|
| Cursor Agent | 2026 | Kódgenerálás, scaffold |
| Claude / ChatGPT | 2026 | Architektúra review |
| Google Gemini API | `gemini-3.5-flash-lite`, `gemini-embedding-001` | Osztályozás, embedding, forrásolt RAG-válasz (kulccsal) |

## Felhasználási területek

- Termék dokumentáció (vision, scope)
- Backend/frontend implementáció
- Forrásolt karbantartási asszisztens a lezárt jegyek megoldási jegyzeteiből
- Tesztek generálása
- ADR vázlatok

## Tiltások

- PII (név, teljes cím) nem kerül AI promptba
- Secret, JWT kulcs, API key nem kerül promptba
- Éles jelszavak nem kerülnek promptba

## Kritikus döntések (emberi)

1. FastAPI + pgvector a külön vektor DB helyett
2. Kapacitás-alapú kiosztás round-robin helyett
3. Hash embedding fallback eltávolítása; kulcs nélkül nincs hamis szemantikus keresés
4. Mailpit dev e-mailhez
5. JWT stateless auth

## Kockázatok

- AI hallucináció → relevanciaküszöb, forrásjegyek, bizonytalanság jelzése és manuális verification log
- Generált kód security → threat model + auth tesztek
- Licenc → MIT, nyílt forráskódú libek
