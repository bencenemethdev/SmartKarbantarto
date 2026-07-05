# SmartKarbantartó

Ez a repository a SmartKarbantartó szakdolgozatot tartalmazza, valamint egy működőképes PoC implementációt az AI-alapú épületüzemeltetési jegykezelő rendszer bemutatására.

A cél nem egy teljesen produkciós rendszer kiépítése, hanem egy jól demonstrálható, gyorsan futtatható prototípus bemutatása lakóparkok és társasházak karbantartási folyamataira.

## Jelenlegi állapot

A projekt jelenleg a következő állapotban van:

- PoC backend és frontend is működőképes helyi környezetben
- In-memory demo API a gyors bemutatáshoz, külön PostgreSQL/pgvector nélkül
- AI-alapú kategorizálás és prioritás meghatározás, szabályalapú fallback nélkül is működőképes
- Jegykezelési flow: létrehozás, kiosztás, lezárás, hasonló korábbi esetek megjelenítése
- Dokumentált szakdolgozati anyag a docs/ mappában
- PoC smoke tesztek és build ellenőrzés jelenleg is futtatható

Fontos megjegyzés: a repository tartalmaz egy teljesebb backend architektúrát is (FastAPI + SQLAlchemy + Alembic), de a legkönnyebben bemutatható, legstabilabb élmény a PoC mód, ami az in-memory adattárolásra épül.

## Főbb funkciók

- Hibabejelentés lakói felhasználók által
- Jegyek cím, leírás, helyszín alapján történő rögzítése
- AI-alapú kategorizálás és prioritás meghatározás
- Kapacitás alapján történő technikus-kiosztás
- Jegyek lezárása megoldási jegyzettel
- Hasonló korábbi esetek ajánlása a jegy megoldásához
- Bejelentkezés szerepköralapú hozzáféréssel
- Adminisztrátori összesítő metrikák

## Technológiai stack

- Backend: Python 3.12+, FastAPI, Pydantic, SQLAlchemy, Alembic
- Frontend: React 18, TypeScript, Vite
- Adatbázis: PostgreSQL 16 + pgvector (teljes verzió), valamint in-memory demo a PoC-hoz
- AI: Google Gemini API opcionálisan, szabályalapú fallback alapértelmezett
- Infrastrukturális eszközök: Docker Compose, Mailpit, pytest

## Gyors indítás

### 1) Windows PoC indítása egyetlen paranccsal

A legegyszerűbb mód a PoC futtatása a mellékelt indító szkripttel:

```powershell
powershell -ExecutionPolicy Bypass -File .\start-poc.ps1
```

Ez elindítja:
- a backendet az 127.0.0.1:8000 címen
- a frontendet az 127.0.0.1:5173 címen

### 2) Manuális indítás két terminálban

Backend:

```powershell
cd backend
python -m uvicorn app.poc:app --host 127.0.0.1 --port 8000
```

Frontend:

```powershell
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

### 3) Docker Compose használat

Ha a teljes környezetet szeretnéd kipróbálni (DB, Mailpit, API, web), akkor a projekt gyökérkönyvtárában:

```powershell
copy .env.example .env
docker compose up --build
```

Várható elérések:
- API: http://localhost:8000/docs
- Web UI: http://localhost:5173
- Mailpit: http://localhost:8025

## Demo felhasználók

A PoC-ban a következő demo fiókok érhetők el. A jelszó minden esetben:

```text
demo1234
```

- Bejelentő: lako1@demo.local
- Szerelő: szerelo1@demo.local
- Admin: admin@demo.local

## Demo flow

A PoC bemutatására a következő egyszerű útvonal használható:

1. Belépés egy riporterként
2. Új hibajegy rögzítése
3. A rendszer automatikusan kategorizálja a jegyet és kiosztja a legmegfelelőbb technikusnak
4. A technikus megnyitja a hozzárendelt jegyet
5. A technikus lezárja a jegyet megoldási jegyzettel
6. A rendszer hasonló korábbi eseteket ajánl a későbbi megoldáshoz

## Tesztelés

A PoC tesztek jelenleg a következő módon futtathatók:

```powershell
cd backend
pytest tests/test_poc_api.py -q
```

A teljesebb backend tesztkészlet a Docker/DB környezet jelenlétével fut jól, de a PoC céljára a fenti smoke teszt elegendő.

## Projekt struktúra

- backend/: FastAPI backend és PoC implementáció
- frontend/: React + TypeScript frontend
- docs/: szakdolgozati dokumentáció és architektúra anyagok
- docker-compose.yml: lokális fejlesztési környezet
- start-poc.ps1: gyors PoC indító szkript

## Dokumentáció

A szakdolgozati dokumentáció teljes anyaga a docs/ mappában található, kezdve a fő index fájllal:

- docs/00_index.md

## Konfiguráció

A Docker és a teljes backend használatához másold a .env.example fájlt .env néven.

Fontosabb változók:

- DATABASE_URL: PostgreSQL kapcsolat stringje
- JWT_SECRET: JWT aláírási kulcs
- GEMINI_API_KEY: opcionális, ha üres, a rendszer szabályalapú fallbackre tér vissza
- CORS_ORIGINS: engedélyezett frontend originok

## Licenc

A projekt jelenlegi állapota tartalmazhat szakdolgozati és demo célú anyagokat; a részletekért lásd a dokumentációt és a projektben található licencinformációkat.
