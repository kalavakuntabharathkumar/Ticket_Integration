from triage import predict_priority

def test_classifier_returns_supported_priority():
    result = predict_priority("Cannot access account", "Login fails for every attempt")
    assert result in {"low", "medium", "high"}

def test_empty_ticket_gets_medium_fallback():
    assert predict_priority("", "") == "medium"
