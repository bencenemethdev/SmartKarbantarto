# Metrics

## North Star

**Mean Time To Resolve (MTTR):** Átlagos idő a jegy létrehozása és RESOLVED státusz között.

Mérés: `AVG(resolved_at - created_at)` SQL lekérdezés az adatbázisból.

## Guardrail metrikák

1. **Misclassification rate:** AI által jelzett confidence < 0.7 aránya (ai_metadata)
2. **Assignment failure rate:** NEW státuszban maradt jegyek / összes jegy
3. **Email delivery rate:** notifications.status = sent / összes notification

## MVP mérési terv

- Demo környezetben manuális mintavétel 20 bejelentésre
- Teszt adatokból SQL riport generálás
- Nincs éles analytics; elég a docs + ad-hoc lekérdezés
