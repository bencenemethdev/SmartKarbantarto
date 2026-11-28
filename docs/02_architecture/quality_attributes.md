# Quality Attributes

## Lista

1. **Availability** – API elérhető fejlesztői környezetben Dockerrel
2. **Performance** – Jegy létrehozás < 3s fallback módban
3. **Security** – JWT auth, RBAC, nincs secret a repóban
4. **Maintainability** – Moduláris service réteg, ADR-ek
5. **Observability** – Strukturált log, health endpoint
6. **Reliability** – AI fallback szabályokra
7. **Usability** – Egyszerű 3 mezős bejelentő űrlap
8. **Testability** – Mock-olható AI, integrációs tesztek

## Scenario 1: Gemini API kiesés

- **Forrás:** Rendszer
- **Stimulus:** Gemini timeout
- **Környezet:** Normál működés
- **Artefakt:** AIService
- **Válasz:** Fallback kulcsszó osztályozás, jegy továbbra is létrejön
- **Mérőszám:** 100% sikeres ticket create fallbackkel

## Scenario 2: Nincs szabad szerelő

- **Forrás:** Bejelentő
- **Stimulus:** Új jegy létrehozás
- **Környezet:** Minden szerelő tele
- **Artefakt:** AssignmentService
- **Válasz:** Jegy NEW státuszban marad, hiba nélkül
- **Mérőszám:** HTTP 200, status=NEW
