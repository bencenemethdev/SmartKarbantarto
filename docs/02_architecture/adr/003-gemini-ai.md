# ADR-003: Gemini AI osztályozás és embedding

**Státusz:** Accepted  
**Dátum:** 2026-11-28

## Context

AI kategorizálás, 768 dimenziós `gemini-embedding-001` retrieval és forrásolt válaszgenerálás a lezárt megoldási jegyzetekből.

## Decision

Google Gemini API az osztályozáshoz, embeddinghez és a bejelentkezett asszisztenshez. Az embeddingek feladatcímkéje dokumentum/query szerep szerint különbözik. A RAG csak ugyanazzal a modellel készült, releváns lezárt eseteket használja. Személyes adat nem tehető a promptba.

## Alternatívák

- OpenAI: fizetős
- Lokális LLM: erőforrás igényes
- Csak szabályok: kevésbé flexibilis

## Következmények

+ Modellek konfigurálhatók a `.env` fájlban  
+ Fallback szabályok API nélkül is  
- Külső függőség és költség
- A valós provider-kapcsolat Gemini-kulccsal külön ellenőrzendő

## Verification

verification_log; `test_classification.py`, `test_similar_and_security.py` és a RAG retrieval kiértékelő parancs.
