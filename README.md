# SmartKarbantartó PoC

Ez a repository egy egyszerűen futtatható demonstrációs alkalmazást tartalmaz egy AI-alapú, lakóparkok és társasházak számára készült hibabejelentési rendszerhez.

## Mi van benne?

- FastAPI backend in-memory adattárolással
- React + Vite frontend
- Demo felhasználók és jegykezelési folyamat
- Egyszerű smoke tesztek és build ellenőrzés

## Gyors indítás

### 1. Egy parancsos PoC indítás

A legegyszerűbb mód a PoC elindítására az, hogy a projekt gyökeréből futtatod a `start-poc.ps1` szkriptet:

```powershell
powershell -ExecutionPolicy Bypass -File .\start-poc.ps1
```

Ez egyszerre elindítja a backendet és a frontend fejlesztői szervert, és megnyitja a webes felületet a böngésződben.

### 2. Manuális indítás

Ha szeretnéd külön-külön indítani a szolgáltatásokat, a következő parancsokat használhatod:

Backend:

```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.poc:app --host 127.0.0.1 --port 8000
```

Frontend:

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

### 3. Tesztek

```powershell
cd backend
git checkout main
pytest tests/test_poc_api.py -q
```

## Demo felhasználók

- Bejelentő: lako1@demo.local
- Szerelő: szerelo1@demo.local
- Admin: admin@demo.local

Jelszó minden esetben:

```text
demo1234
```

## Főbb funkciók

- új hibabejelentés létrehozása
- automatikus kategorizálás és technikus kiosztás
- jegy lezárása megoldási jegyzettel
- hasonló korábbi esetek megjelenítése
- szerepköralapú hozzáférés és admin metrikák
