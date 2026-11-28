# Capability Map

| Capability | Kategória | Evidence | Teszt | Státusz |
|------------|-----------|----------|-------|---------|
| Hibabejelentés és státusz követés | Value | [ux_flows.md](ux_flows.md) | [test_tickets_api.py](../../backend/tests/test_tickets_api.py) | Done |
| AI-alapú kategorizálás és prioritás | Value | [verification_log.md](../07_ai/verification_log.md) | [test_classification.py](../../backend/tests/test_classification.py) | Done |
| Kapacitás-alapú automatikus kiosztás | Value | [test_assignment.py](../../backend/tests/test_assignment.py) | [test_tickets_api.py](../../backend/tests/test_tickets_api.py) | Done |
| Hasonló esetek ajánlása | Value | [test_similar_and_security.py](../../backend/tests/test_similar_and_security.py) | [test_tickets_api.py](../../backend/tests/test_tickets_api.py) | Done |
| Forrásolt karbantartási RAG-asszisztens | Value | [assistant-rag.md](../assistant-rag.md) | [test_similar_and_security.py](../../backend/tests/test_similar_and_security.py) | Kulcs nélküli viselkedés tesztelt; élő Gemini-kulcs szükséges |
| Bejelentkezés és szerepkör-alapú hozzáférés | Productization | [api.md](../03_design/api.md) | [test_auth.py](../../backend/tests/test_auth.py) | Done |
| E-mail értesítés kiosztáskor | Productization | Mailpit http://localhost:8025 | [test_tickets_api.py](../../backend/tests/test_tickets_api.py) | Done |
| CI pipeline és healthcheck | Productization | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) | Ruff + backend suite + frontend build | Workflow hozzáadva; GitHub futás még szükséges |
| Threat model és secrets hygiene | Productization | [threat_model.md](../05_security_ops/threat_model.md) | [test_similar_and_security.py](../../backend/tests/test_similar_and_security.py) | Done |
