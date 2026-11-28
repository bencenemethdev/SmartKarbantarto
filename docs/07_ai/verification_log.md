# Verification Log

| ID | AI állítás | Kockázat | Ellenőrzés | Eredmény | Következtetés |
|----|------------|----------|------------|----------|---------------|
| V-001 | bcrypt jelszó hash biztonságos | Gyenge hash | passlib bcrypt teszt | PASS test_similar_and_security | bcrypt marad |
| V-002 | JWT exp datetime működik | Token azonnal lejár | login + me endpoint | PASS test_auth | timedelta exp |
| V-003 | Kulcsszó osztályozás WATER | Rossz kategória | 5 parametrize teszt | PASS test_classification | fallback megbízható |
| V-004 | Assignment specialty szűrés | Rossz szerelő kapja | integration teszt | PASS test_assignment | specialty filter OK |
| V-005 | Reporter nem resolve-olhat | Privilege escalation | API 403 teszt | PASS test_tickets_api | RBAC működik |
| V-006 | Min 20 char resolution note | Üres megoldások | 422 teszt | PASS test_tickets_api | validáció OK |
| V-007 | pgvector similar cases | Üres ajánlás | seed + API teszt | PASS test_tickets_api | embedding működik |
| V-008 | Kulcs nélküli embedding nem állít elő hamis vektort | Hamis szemantikus egyezés | `test_embed_text_without_api_key` | PASS | Nincs embedding, RAG nem állít valótlan relevanciát |
| V-009 | Health DB check | Hamis ok státusz | health endpoint | PASS test_auth | DB ellenőrzés |
| V-010 | Error object konzisztens | Frontend parse fail | 401/403 response shape | PASS test_auth | ErrorResponse schema |
| V-011 | Email notification sent | Szerelő nem értesül | ticket create + Mailpit | PASS manuális demo | SMTP config helyes |
| V-012 | Docker quickstart 15 perc | Nem fut az értékelés | compose up | PASS lokál | README pontos |
| V-013 | Asszisztens authot és forrásokat követel | Jogosulatlan vagy forrás nélküli válasz | `test_assistant_requires_authentication`, `test_assistant_returns_retrieved_case_as_source` | PASS helyi teszt | Gemini hívás mockolt |
| V-014 | Gemini-kulcs hiányakor nincs generált válasz | Hallucinált/hamis válasz | `test_assistant_reports_missing_api_key`, élő API próba | PASS | HTTP 503 `AI_NOT_CONFIGURED` |
| V-015 | Retrieval gold set mérhető | Relevancia nem reprodukálható | `python -m app.scripts.evaluate_rag` | PASS, 5 szintetikus eset | Hit@1=1.0, Hit@k=1.0, MRR=1.0; valós korpuszon újramérendő |
| V-016 | Nem létező forrásazonosító nem kerülhet a válaszba | Hamis citation | `test_assistant_removes_unretrieved_citations_and_adds_real_sources` | PASS | Csak retrievalből jövő ID marad |
| V-017 | Eltérő embedding modellek vektorai nem keverednek | Hibás relevancia | `test_similar_cases_excludes_embeddings_from_other_models` | PASS | Modellazonosító szerint szűr |
| V-018 | Gemini embedding API-hozzáférés | Kulcs/model/beállítás hibás | 1 rövid embedding-kérés | PASS, 768 dimenzió | Kulcs helyben marad, nincs repository-ban |
| V-019 | RAG válaszgenerálás és forrás | Nincs grounded válasz | 1 kérdés szintetikus seed adaton | PASS | Magyar válasz, releváns forrásjegy megjelent |
| V-020 | Többfordulós visszakérdezés megőrzi a kontextust | Elvesző beszélgetési hivatkozás | Élő Gemini-kérés előzményes kérdéssel | PASS | A csapjavítás esetét találta és forrásként megjelenítette |
