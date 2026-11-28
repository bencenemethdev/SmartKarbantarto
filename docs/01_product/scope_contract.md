# Scope Contract

## MVP user stories

### US-1: Hibabejelentés
Bejelentőként hibát jelentek be címmel, leírással és helyszín kóddal.

**Elfogadás:** Given bejelentett felhasználó, When érvényes űrlapot küld, Then jegy NEW/ASSIGNED státusszal létrejön.

### US-2: AI osztályozás
A rendszer AI-val (vagy fallbackkel) kategóriát és prioritást ad.

**Elfogadás:** Given új jegy, When mentés, Then category és priority kitöltve, ai_metadata.source jelzi a forrást.

### US-3: Automatikus kiosztás
A rendszer a legalkalmasabb szabad szerelőhöz rendeli a jegyet.

**Elfogadás:** Given elérhető szerelő kapacitással, When jegy létrejön, Then assigned_to kitöltve és e-mail kimegy.

### US-4: Lezárás jegyzettel
Szerelő megoldási jegyzettel zárja le a jegyet.

**Elfogadás:** Given hozzárendelt szerelő, When min. 20 karakteres jegyzet, Then status=RESOLVED és embedding mentve.

### US-5: Hasonló esetek
Új jegynél korábbi hasonló megoldások megjelennek.

**Elfogadás:** Given korábbi WATER jegy lezárva jegyzettel, When új hasonló WATER jegy, Then similar_cases nem üres.

### US-6: Karbantartási asszisztens
Bejelentkezett felhasználó természetes nyelven kérdez korábban megoldott hibákról.

**Elfogadás:** A kérdésből szemantikus keresés indul a lezárt esetek megoldási jegyzetei között; a válasz visszaadja a felhasznált jegyeket forrásként. Küszöb alatti relevancia esetén a rendszer nem generál választ, és ezt egyértelműen jelzi. Az előzmény legfeljebb 8 üzenet, a kérdés legfeljebb 2000 karakter.

## Stretch

- Rate limiting API-n
- Feature flag AI ki/bekapcsolásra
- Admin dashboard

## Korlátok

- Egy épület, egy tenant
- Gemini API-kulcs szükséges az AI-osztályozáshoz és a RAG-asszisztenshez; a kulcs nélküli szabályalapú fallback csak az osztályozásra vonatkozik
- A Gemini-nek küldött kérdések és kiválasztott megoldási jegyzetek nem tartalmazhatnak személyes vagy érzékeny adatot
- Web UI, nem natív mobil

## Definition of Done (release)

- README quickstart 15 percen belül fut
- 30+ automata teszt, CI zöld
- Dokumentáció kitöltve, AI logok megvannak
- Demo script végigfuttatható
