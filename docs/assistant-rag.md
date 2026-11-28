# Karbantartási RAG-asszisztens

## Hatókör

Az asszisztens bejelentkezett felhasználókkal beszélget a korábban lezárt karbantartási esetekről. A válasz alapjául szolgáló megoldási jegyzeteket PostgreSQL/pgvector adja vissza; a felület minden válasz alatt megmutatja a forrásjegyeket és a hasonlósági értékeket.

Az asszisztens nem általános javítási kézikönyv, nem módosít jegyet, és veszélyes villany-, gáz- vagy szerelési feladatokhoz nem ad lépésenkénti útmutatót. Ha nincs elég releváns lezárt eset, ezt közli, nem kér generált választ a modelltől.

## Adatfolyam

1. A hitelesített kliens elküldi a kérdést és legfeljebb nyolc előzményüzenetet.
2. A backend az utolsó négy fordulót a kérdéssel együtt használja a visszakérdezések értelmezésére, majd `QUESTION_ANSWERING` feladatú, 768 dimenziós Gemini embeddinget készít.
3. A pgvector csak lezárt jegyek megoldási jegyzetei között keres, és a `RAG_MIN_SIMILARITY` küszöb alatti találatokat eldobja.
4. A releváns jegycímek és megoldási jegyzetek bekerülnek a generálási promptba.
5. A válaszban csak a ténylegesen visszakeresett jegyek citation ID-ja maradhat; az API a felhasznált forrásjegyeket és relevanciát is visszaadja.

Az embedding modell és feladat típusa konzisztens: mentéskor `RETRIEVAL_DOCUMENT`, általános hasonlóeset-kereséskor `RETRIEVAL_QUERY`, a beszélgető asszisztensnél `QUESTION_ANSWERING`. A jelenlegi alapértelmezett embedding modell `gemini-embedding-001`; a tárolt vektor dimenziószáma 768.

## Konfiguráció és indexelés

A Gemini-kulcs csak a fejlesztő saját, git által figyelmen kívül hagyott `.env` fájljában szerepelhet:

```dotenv
GEMINI_API_KEY=<saját kulcs>
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
RAG_TOP_K=5
RAG_MIN_SIMILARITY=0.35
```

Meglévő adatbázis megoldási jegyzeteinek újraindexelése:

```powershell
docker compose exec api python -m app.scripts.reindex_embeddings
```

A parancs minden jegyzethez valódi embeddinget kér, és csak akkor commitol, ha valamennyi rekord feldolgozása sikerült. Kulcs nélkül vagy szolgáltatáshiba esetén nem ír részleges eredményt.

## Kiértékelés

A `backend/app/services/rag_evaluation.py` öt szintetikus kérdésből és ismert releváns jegycímből álló gold setet használ. Futtatás:

```powershell
docker compose exec api python -m app.scripts.evaluate_rag
```

Az értékelés a keresési réteget méri, nem a generált válasz ténybeli pontosságát:

- `Hit@1`: a releváns eset első helyen szerepel-e
- `Hit@k`: a releváns eset bekerült-e a visszaadott top-k találatba
- `MRR`: a releváns eset rangsorhelyének reciprok átlaga

A demo gold set nem helyettesíti a valós, anonimizált adatokkal végzett szakdolgozati mérést. Külső eredményként csak a ténylegesen lefuttatott, dokumentált eredmény közölhető.

## Adatvédelem és biztonsági korlátok

- Az API végpont bejelentkezést követel, a kérdés legfeljebb 2000 karakter, az előzmény legfeljebb nyolc üzenet.
- A prompt nem tartalmaz bejelentői e-mailt vagy lakáscímet, de a felhasználói kérdés és a kiválasztott megoldási jegyzetek elküldésre kerülnek a Gemini API-nak.
- A felület ezért figyelmeztet, hogy ne kerüljön a kérdésbe személyes vagy érzékeny adat.
- Az előzmény csak a kliens memóriájában él; szerveroldali chatnaplózás nincs.
- A nyers beszélgetés nem kerül automatikusan tanítóadatként vagy tudásbázis-bejegyzésként elmentésre. Csak a lezárt, szerelő által dokumentált megoldási jegyzetek indexelődnek automatikusan.
- A forrásjegyzetek adatainak meg kell felelniük az adatkezelési és megőrzési szabályoknak, mielőtt valós felhasználói adatokkal indexeljük őket.

## Külső függőség

Gemini API-kulcs nélkül a RAG chat nem válaszol: az API `AI_NOT_CONFIGURED` hibát ad. Ezt a rendszer nem helyettesíti hash-vektorral vagy kitalált válasszal.

2026-11-28-án a helyi kulccsal sikeres volt egy 768 dimenziós embedding-kérés és egy forrásolt magyar válaszgenerálás. Az öt szintetikus demókérdésen a Hit@1, Hit@k és MRR egyaránt 1.0 lett. Ez kizárólag technikai smoke test, nem valós korpuszon végzett szakdolgozati eredmény. A Gemini-kulcs nincs a repository-ban, csak a git által figyelmen kívül hagyott helyi `.env` fájlban.