
from engine.risk_predictor import calculate_risk


def test_low_risk_score():
    risk = calculate_risk(
        error_count=1,
        cpu_percent=20,
        memory_percent=40,
    )

    assert risk["score"] == 5
    assert risk["level"] == "LOW"


def test_medium_risk_score():
    risk = calculate_risk(
        error_count=7,
        cpu_percent=50,
        memory_percent=60,
    )

    assert risk["score"] == 35
    assert risk["level"] == "MEDIUM"


def test_high_risk_score():
    risk = calculate_risk(
        error_count=10,
        cpu_percent=90,
        memory_percent=90,
    )

    assert risk["score"] == 88.75
    assert risk["level"] == "HIGH"


def test_risk_score_never_exceeds_100():
    risk = calculate_risk(
        error_count=100,
        cpu_percent=100,
        memory_percent=100,
    )

    assert risk["score"] <= 100


def test_zero_risk():
    risk = calculate_risk(
        error_count=0,
        cpu_percent=20,
        memory_percent=30,
    )

    assert risk["score"] == 0
    assert risk["level"] == "LOW"
