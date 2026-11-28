# Product Vision – SmartKarbantartó

## Probléma

Társasházakban és lakóparkokban a hibabejelentések gyakran telefonon, e-mailben vagy papíron érkeznek. A kiosztás manuális, a szerelők nem látják a korábbi hasonló megoldásokat, ezért ugyanazokat a hibákat többször, hosszabban javítják.

## Célfelhasználók

**Bejelentő (lakó)** – Gyorsan be szeretné jelenteni a hibát, és követni a státuszt. Frusztráció: nem tudja, ki fogja javítani és mikor.

**Szerelő** – Egy helyen szeretné látni a kiosztott munkákat, a kategóriát és a korábbi megoldásokat. Frusztráció: hiányzó kontextus, túlterhelés.

## Értékajánlat

- AI automatikusan kategorizálja és priorizálja a bejelentést
- A rendszer a szabad kapacitású szerelőhöz rendeli a jegyet
- E-mail értesítés kiosztáskor
- Korábbi hasonló esetek megoldása megjelenik a szerelőnek
- Bejelentkezett felhasználó forrásokkal alátámasztott asszisztenst kérdezhet a lezárt esetekről

## Siker definíció

- **North Star:** Lezárt jegyek átlagos kiszolgálási ideje (created → resolved)
- **Guardrail 1:** Rossz kategóriába sorolt jegyek aránya (< 15%)
- **Guardrail 2:** Kiosztás sikertelenség aránya (nincs szabad szerelő)

## Non-goals

- Mobil natív app, push notification
- Multi-tenant SaaS több épületre
- Chat a bejelentő és szerelő között
- Saját LLM fine-tuning

## Kockázatok

| Kockázat | Mitigáció |
|----------|-----------|
| Gemini API kiesés | Szabály alapú fallback osztályozás |
| Rossz AI kategorizálás | Verification log + manuális felülvizsgálat minták |
| PII kikerül az AI promptba | Adatminimalizálás, felületi figyelmeztetés, személyes adatot nem tartalmazó tesztadatok |
| RAG hallucinál | Relevanciaküszöb, csak lezárt esetek kontextusa, a felhasznált forrásjegyek megjelenítése |
| E-mail nem érkezik meg | Mailpit devben, notification státusz naplózás |
