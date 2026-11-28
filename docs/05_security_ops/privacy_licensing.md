# Privacy & Licensing

## Adatkategóriák

- Email, név (users) – PII
- Lakás kód (location) – nem teljes cím
- Jegy leírás – felhasználó által megadott tartalom
- AI metadata – nincs nyers prompt tárolva

## Adatáramlás

User → API → PostgreSQL  
API → Gemini: osztályozáshoz cím/leírás/helyszínkód; RAG-hoz a kérdés, rövid beszélgetési előzmény és kiválasztott lezárt megoldási jegyzetek. A RAG prompt nem küldi a felhasználó e-mailjét.
API → SMTP → szerelő email

## Megőrzés

Demo: korlátlan; éles terv: 2 év lezárt jegyek után törlés.

## AI adatkezelés

- GEMINI_API_KEY csak env-ben
- A felület jelzi, hogy a kérdés és releváns megoldási jegyzet külső AI-szolgáltatóhoz kerül.
- Személyes vagy érzékeny adat nem adható meg az asszisztensnek; a valós korpuszt indexelés előtt anonimizálni kell.
- A beszélgetési előzmény csak a kliens memóriájában él, szerveroldali chatnaplózás nincs.
- Hallgató felelős a Google AI feltételeinek betartásáért

## Licenc

Projekt: MIT  
Fő függőségek: FastAPI (MIT), React (MIT), PostgreSQL (PostgreSQL License)
