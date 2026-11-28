# API Documentation

Base URL: `http://localhost:8000/api/v1`  
OpenAPI: `http://localhost:8000/docs`

## Auth

`POST /auth/login` – body: `{email, password}` → `{access_token}`  
`GET /auth/me` – Bearer token → User

## Tickets

| Method | Path | Auth | Leírás |
|--------|------|------|--------|
| POST | /tickets | REPORTER, ADMIN | Új jegy |
| GET | /tickets | any | Lista (szerepkör szerint szűrve) |
| GET | /tickets/{id} | owner/assignee | Részletek + similar_cases |
| POST | /tickets/{id}/resolve | TECHNICIAN | Lezárás jegyzettel |

## Karbantartási asszisztens

`POST /assistant/chat` – bármely bejelentkezett szerepkör használhatja.

Kérés:

```json
{
  "question": "Mit javítottak meg, amikor a konyhai csap csöpögött?",
  "history": []
}
```

Az előzmény legfeljebb 8, `user` vagy `assistant` szerepű üzenetből állhat; egy kérdés és egy előzményelem legfeljebb 2000 karakteres.

Válasz: `answer` és `sources` lista (`ticket_id`, `title`, `category`, `note_text`, `similarity`). Releváns forrás hiányakor az API forráslista nélküli, korlátozott választ ad. Gemini-kulcs hiányakor `503 AI_NOT_CONFIGURED` a válasz.

## Példa: új jegy

```json
POST /tickets
Authorization: Bearer <token>
{
  "title": "Csöpög a csap",
  "description": "A konyhai csaptelep alatt víz gyűlik.",
  "location": "A/12"
}
```

Response 200:
```json
{
  "id": 4,
  "category": "WATER",
  "priority": "MEDIUM",
  "status": "ASSIGNED",
  "similar_cases": [{"ticket_id": 1, "title": "...", "note_text": "...", "similarity": 0.85}]
}
```

## Hibakódok

| HTTP | code | Jelentés |
|------|------|----------|
| 401 | UNAUTHORIZED | Nincs token |
| 403 | FORBIDDEN | Rossz szerepkör |
| 404 | NOT_FOUND | Jegy nem létezik |
| 422 | validation | Pydantic validáció |

## System

`GET /health` – auth nélkül, DB státusz
