from app.services.ai_evaluation import EVALUATION_CASES, evaluate_rule_classifier


def test_rule_classifier_evaluation_shape():
    result = evaluate_rule_classifier()

    assert result["total_cases"] == len(EVALUATION_CASES)
    assert 0 <= result["category_accuracy"] <= 1
    assert 0 <= result["priority_accuracy"] <= 1
    assert result["fallback_source"] == "rules"
    assert len(result["items"]) == len(EVALUATION_CASES)


def test_rule_classifier_evaluation_has_successful_category_cases():
    result = evaluate_rule_classifier()

    assert any(item["category_ok"] for item in result["items"])
    assert any(item["source"] == "rules" for item in result["items"])
