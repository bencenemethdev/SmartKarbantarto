# UX Flows

## Flow 1: Bejelentő – hibabejelentés

**Cél:** Lakó rögzít egy hibát.

**Előfeltétel:** Bejelentkezett REPORTER szerepkör.

**Lépések:**
1. `/new` oldalon kitölti a címet, leírást, helyszín kódot
2. Elküldi az űrlapot
3. Sikeres visszajelzés: jegy azonosító és státusz

**Siker:** Jegy létrejön, kategória és prioritás beállítva.

**Empty state:** Nincs korábbi jegy – üzenet: „Még nincs jegy.”

**Hibák:**
- Validációs hiba: érthető mezőszintű üzenet
- Nincs bejelentkezve: átirányítás loginra
- Szerver hiba: „Ismeretlen hiba történt.”

## Flow 2: Szerelő – jegy lezárása

**Cél:** Szerelő megoldja és dokumentálja a hibát.

**Előfeltétel:** TECHNICIAN, hozzárendelt jegy.

**Lépések:**
1. Jegyek listájából kiválaszt egy tételt
2. Látja a leírást és hasonló korábbi eseteket
3. Megoldási jegyzetet ír (min. 20 karakter)
4. Lezárja a jegyet

**Siker:** Státusz RESOLVED, jegyzet mentve.

## Flow 3: Automatikus kiosztás (háttér)

**Cél:** Új jegy a megfelelő szerelőhöz kerül.

**Lépések:** API létrehozás → AI osztályozás → szerelő választás → e-mail → ASSIGNED státusz.

**Hiba:** Nincs szabad szerelő → jegy NEW marad.

## Flow 4: Karbantartási asszisztens

**Cél:** Bejelentkezett felhasználó korábbi lezárt esetekből kap választ.

**Lépések:**
1. Megnyitja az Asszisztens nézetet.
2. Kérdést ír be vagy egy javasolt kérdést választ.
3. Az API releváns lezárt megoldásokat keres a pgvector adatbázisban.
4. A válasz és a felhasznált forrásjegyek megjelennek.

**Hibaállapotok:** API-kulcs hiányzik; nincs kellően releváns eset; a külső AI-szolgáltatás nem érhető el.
