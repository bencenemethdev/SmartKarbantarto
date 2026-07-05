from dataclasses import dataclass

from app.services.ticket_service import classify_with_rules


@dataclass(frozen=True)
class EvaluationCase:
    id: str
    title: str
    description: str
    expected_category: str
    expected_priority: str


EVALUATION_CASES: tuple[EvaluationCase, ...] = (
    EvaluationCase(
        "AI-001",
        "Csap hiba a furdoben",
        "A furdoszobai csap folyamatosan csopog, a mosdo alatt viz gyulik.",
        "WATER",
        "MEDIUM",
    ),
    EvaluationCase(
        "AI-002",
        "Nincs meleg a nappaliban",
        "A radiator hideg maradt, a helyiseg nem fut fel.",
        "HEATING",
        "HIGH",
    ),
    EvaluationCase(
        "AI-003",
        "Villanykapcsolo nem mukodik",
        "A folyoson a villany nem kapcsol fel, sotet marad a kozos terulet.",
        "ELECTRIC",
        "HIGH",
    ),
    EvaluationCase(
        "AI-004",
        "Lift megallt",
        "A lift a masodik emeleten all, az ajto nem nyilik.",
        "COMMON_AREA",
        "URGENT",
    ),
    EvaluationCase(
        "AI-005",
        "Kozos ajto csapodik",
        "A kozos bejarati ajto hangosan csapodik es nehezen zarodik.",
        "COMMON_AREA",
        "MEDIUM",
    ),
    EvaluationCase(
        "AI-006",
        "Altalanos karbantartasi keres",
        "A taroloban egy polc meglazult, javitast kerek.",
        "OTHER",
        "MEDIUM",
    ),
)


def evaluate_rule_classifier() -> dict:
    items = []
    category_hits = 0
    priority_hits = 0

    for case in EVALUATION_CASES:
        result = classify_with_rules(case.title, case.description)
        category_ok = result.category == case.expected_category
        priority_ok = result.priority == case.expected_priority
        category_hits += int(category_ok)
        priority_hits += int(priority_ok)
        items.append(
            {
                "id": case.id,
                "title": case.title,
                "expected_category": case.expected_category,
                "actual_category": result.category,
                "category_ok": category_ok,
                "expected_priority": case.expected_priority,
                "actual_priority": result.priority,
                "priority_ok": priority_ok,
                "source": result.source,
                "confidence": result.confidence,
            }
        )

    total = len(EVALUATION_CASES)
    return {
        "total_cases": total,
        "category_accuracy": round(category_hits / total, 3),
        "priority_accuracy": round(priority_hits / total, 3),
        "fallback_source": "rules",
        "items": items,
    }
