# Data Model

## users
| Mező | Típus | Leírás |
|------|-------|--------|
| id | int PK | |
| email | string unique | Bejelentkezés |
| password_hash | string | bcrypt |
| name | string | Megjelenített név |
| role | enum | REPORTER, TECHNICIAN, ADMIN |

## technician_profiles
| Mező | Típus | Leírás |
|------|-------|--------|
| user_id | FK users | 1:1 |
| max_capacity | int | Max aktív jegy |
| specialties | string[] | Kategória szűrés |
| is_available | bool | Elérhető-e |
| last_assigned_at | timestamp | Kiosztás tie-break |

## tickets
| Mező | Típus | Leírás |
|------|-------|--------|
| reporter_id | FK | Bejelentő |
| title, description, location | string | Bejelentés |
| category, priority, status | string | AI + workflow |
| assigned_to | FK nullable | Szerelő |
| ai_metadata | JSON | AI forrás, confidence |

## resolution_notes
| Mező | Típus | Leírás |
|------|-------|--------|
| ticket_id | FK unique | 1:1 jeggyel |
| note_text | text | Megoldás leírása |
| embedding | vector(768) | Hasonlóság keresés |
| embedding_model | string nullable | A vektor embedding modellje; eltérő modellek vektorai nem keverhetők |

## Migráció

Alembic: `backend/alembic/versions/`  
Seed: `python -m app.scripts.seed`

## Adatélettartam

Demo adatok; élesben retention policy: lezárt jegyek 2 év (terv).
