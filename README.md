# SmartKarbantartó PoC

Ez a repository egy egyszerűen futtatható demonstrációs alkalmazást tartalmaz egy AI-alapú, lakóparkok és társasházak számára készült hibabejelentési rendszerhez.

## Mi van benne?

- FastAPI backend in-memory adattárolással
- React + Vite frontend
- Demo felhasználók és jegykezelési folyamat
- Egyszerű smoke tesztek és build ellenőrzés

## Gyors indítás

### 1. Backend

```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.poc:app --host 127.0.0.1 --port 8000
```

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

### 3. Tesztek

```powershell
cd backend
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
