# SmartKarbantartó

A SmartKarbantartó egy AI-támogatott társasházi karbantartási jegykezelő rendszer. A repository adatbázis-alapú API-t, webes felületet, fejlesztői infrastruktúrát és korábbi lezárt esetekből válaszoló, forrásokat megjelenítő RAG-asszisztenst tartalmaz.

## Jelenlegi funkciók

- Bejelentkezés bejelentő, szerelő és admin szerepkörrel
- Hibajegy létrehozása, listázása és részletezése
- Szabályalapú vagy Gemini-alapú kategorizálás és prioritás
- Kapacitás és szakterület alapján történő szerelő-kiosztás
- Lezárás megoldási jegyzettel
- PostgreSQL/pgvector-alapú adatmodell és hasonló lezárt esetek keresése
- Beszélgetési előzményt kezelő karbantartási asszisztens, jegyforrások megjelenítésével
- E-mail értesítés fejlesztői Mailpit kiszolgálóval

## Gyors indítás Windows alatt

Előfeltétel a futó Docker Desktop. A projekt gyökeréből futtasd:

```powershell
powershell -ExecutionPolicy Bypass -File .\start-poc.ps1
```

A szkript első futáskor létrehozza a `.env` fájlt az `.env.example` alapján, majd elindítja a PostgreSQL/pgvector adatbázist, a Mailpitet, az API-t és a webes felületet. Az API induláskor lefuttatja az adatbázis-migrációkat, és létrehozza a demoadatokat. A webes felület automatikusan megnyílik.

- Webes felület: http://localhost:5173
- API dokumentáció: http://localhost:8000/docs
- Mailpit: http://localhost:8025

A szolgáltatások leállítása a projekt gyökeréből:

```powershell
docker compose down
```

Az adatbázis tartós Docker-kötetben tárolódik, ezért a sima leállítás nem törli a jegyeket. A `.env` fájlban add meg a `GEMINI_API_KEY` kulcsot az asszisztens és a valódi embeddingek használatához. A kulcs hiányában az osztályozás szabályalapú, az asszisztens pedig egyértelmű konfigurációs hibát jelez. Titkos kulcsot ne tölts fel a repository-ba.

Éles környezetben állítsd az `APP_ENV` értékét `production`-re, adj meg egy egyedi, legalább 32 karakteres `JWT_SECRET` értéket, és explicit `CORS_ORIGINS` listát használj. A gyenge titokkal vagy wildcard originnel a backend nem indul el production módban.

## RAG-asszisztens beállítása

Állítsd be a `.env` fájlban:

```dotenv
GEMINI_API_KEY=<saját kulcs>
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
```

Ezután építsd újra az API-t:

```powershell
docker compose up -d --build api
```

Meglévő adatbázisnál a korábban kulcs nélkül létrejött megoldási jegyzeteket új embeddingekkel kell indexelni:

```powershell
docker compose exec api python -m app.scripts.reindex_embeddings
```

A beépített demo kérdéskészlet keresési minősége válaszgenerálás nélkül mérhető:

```powershell
docker compose exec api python -m app.scripts.evaluate_rag
```

Az eredmény Hit@1, Hit@k és MRR mutatót ad. A RAG működésének és adatkezelésének részletei: [docs/assistant-rag.md](docs/assistant-rag.md).

## Demo felhasználók

| Szerepkör | E-mail |
|---|---|
| Bejelentő | `lako1@demo.local` |
| Szerelő | `szerelo1@demo.local` |
| Admin | `admin@demo.local` |

A demo fiókok jelszava: `demo1234`.

## Ellenőrzések

Frontend build:

```powershell
cd frontend
npm ci
npm run build
```

Backend tesztek külön PostgreSQL-adatbázissal:

```powershell
docker compose up -d db
docker compose exec -T db createdb -U smartcare smartcare_test
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:TEST_DATABASE_URL = 'postgresql+asyncpg://smartcare:smartcare@localhost:5432/smartcare_test'
.\.venv\Scripts\python.exe -m pytest -q
```

A tesztadatbázist csak egyszer kell létrehozni; későbbi futásokhoz a `createdb` sort hagyd ki.

## Ismert korlát

Az asszisztens jelenleg csak a lezárt hibajegyek megoldási jegyzeteiből válaszol; általános műszaki dokumentumok még nincsenek indexelve, és a beszélgetési előzmény nem kerül adatbázisba. A mérési készlet szintetikus demoadatokra épül, ezért szakdolgozati relevanciaeredményként csak valós, anonimizált esetekkel és Gemini API-kulccsal futtatott kiértékelés után használható.
