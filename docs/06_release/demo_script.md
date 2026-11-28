# Demo Script

Időtartam: ~7 perc

## Előkészület

1. `docker compose up --build`
2. Nyisd meg http://localhost:5173 és http://localhost:8025

## 1. Bejelentkezés bejelentőként (1 perc)

- Email: `lako1@demo.local`, jelszó: `demo1234`
- Ellenőrizd: fejlécben „Kovács Anna (REPORTER)”

## 2. Új hibabejelentés (2 perc)

- Menj „Új bejelentés”
- Cím: „Csöpög a fürdő csap”
- Leírás: „A fürdőszobában állandóan csöpög a csaptelep alatt.”
- Helyszín: „A/12”
- Küldés → státusz ASSIGNED, kategória WATER

## 3. Mailpit ellenőrzés (1 perc)

- Mailpit UI: új e-mail a szerelo1@demo.local címre
- Tartalom: hasonló korábbi eset (#1 csap jegyzet)

## 4. Szerelő lezárás (2 perc)

- Kilépés, bejelentkezés: `szerelo1@demo.local` / `demo1234`
- Nyisd meg az új jegyet
- Látod a hasonló eseteket
- Megoldási jegyzet (min 20 kar): „A gumitömítést cseréltem, teszt után nem csöpög.”
- Lezárás → RESOLVED

## 5. Hibahelyzet (1 perc)

- Bejelentőként próbálj lezárni → 403 (API szinten)

## Zárás

- `/docs` OpenAPI
- `pytest` eredmény említése
