# Threat Model (STRIDE)

| ID | Fenyegetés | Hatás | Mitigáció | Verification |
|----|------------|-------|-----------|--------------|
| T1 | Spoofing – hamis JWT | Illegális hozzáférés | JWT aláírás, secret env-ben | test_auth invalid token |
| T2 | Tampering – ticket módosítás | Adatintegritás sérül | RBAC, csak assignee zárhat | test_resolve forbidden |
| T3 | Repudiation | Vitatott művelet | created_at, audit timestamps | DB mezők |
| T4 | Info disclosure – PII log | Adatvédelem | Nincs PII log/AI promptban | privacy_licensing.md |
| T5 | DoS – sok request | Szolgáltatás lassul | MVP: nincs rate limit (stretch) | Planned |
| T6 | Elevation – reporter resolve | Jogosultság emelés | require_roles middleware | test_reporter_cannot_resolve |
| T7 | Secret in repo | Teljes kompromittálás | .env.example only, gitignore | repo audit |
| T8 | SQL injection | DB kompromittálás | SQLAlchemy ORM | parameterized queries |
| T9 | Prompt injection a kérdésben vagy jegyzetben | Nem megbízható utasítás végrehajtása / kitalált válasz | Forrásadat untrustedként kezelése, csak lezárt esetek, hivatkozások, relevanciaküszöb | RAG tesztek és manuális adversarial review szükséges |
| T10 | PII vagy üzleti adat külső AI-nak küldése | Adatvédelmi incidens | Felületi figyelmeztetés, adatminimalizálás, valós jegyek anonimizálása | Privacy review |

## Attack surface

- Web UI (React)
- REST API /api/v1/*
- SMTP
- Gemini API (outbound)

## Residual risk

Rate limiting nincs MVP-ben; elfogadható demo scope-ban.
RAG-kulcs nélkül az asszisztens nem működik; a valós provider és prompt injection ellenállás külön ellenőrzendő.
