# ADR-004: Kapacitás-alapú kiosztás

**Státusz:** Accepted  
**Dátum:** 2026-06-20

## Context

Automatikus szerelő hozzárendelés túlterhelés elkerülésére.

## Decision

Legkevesebb aktív jegyet viselő elérhető szerelő; specialty szűrés opcionális.

## Alternatívák

- Round-robin: nem veszi figyelembe terhelést
- Manuális kiosztás: nem skálázható

## Következmények

+ Kiegyensúlyozott terhelés  
- Nem veszi figyelembe földrajzi közelséget (non-goal)

## Verification

test_assignment.py
