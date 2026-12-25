
from collector import log_collector
from engine.live_monitor import parse_live_line


def test_parse_valid_log_line():
    event = parse_live_line(
        "2026-12-25 12:30:00 ERROR payment-service Payment timeout"
    )

    assert event["level"] == "ERROR"
    assert event["service"] == "payment-service"
    assert event["message"] == "Payment timeout"
    assert event["source"] == "live"


def test_parse_warning_log_line():
    event = parse_live_line(
        "2026-12-25 12:30:00 WARNING api-gateway High latency"
    )

    assert event["level"] == "WARN"


def test_parse_unstructured_log_line():
    event = parse_live_line("Unexpected application output")

    assert event["level"] == "UNKNOWN"
    assert event["service"] == "unknown"
    assert event["message"] == "Unexpected application output"


def test_parse_empty_line():
    assert parse_live_line("   ") is None


def test_collector_processes_new_events(monkeypatch):
    saved_events = []
    processed_events = []
    saved_risks = []
    processed_risks = []

    lines = [
        "2026-12-25 12:30:00 ERROR payment-service Payment timeout\n",
        "2026-12-25 12:30:01 INFO api-gateway Request completed\n",
    ]

    monkeypatch.setattr(
        log_collector,
        "initialize_database",
        lambda: None,
    )

    monkeypatch.setattr(
        log_collector,
        "follow_file",
        lambda file_path: iter(lines),
    )

    monkeypatch.setattr(
        log_collector,
        "save_event",
        lambda event: saved_events.append(event),
    )

    monkeypatch.setattr(
        log_collector,
        "process_event",
        lambda event: processed_events.append(event),
    )

    monkeypatch.setattr(
        log_collector,
        "calculate_risk",
        lambda error_count: {
            "score": 25.0,
            "level": "LOW",
            "cpu": 10.0,
            "memory": 50.0,
            "error_count": error_count,
        },
    )

    monkeypatch.setattr(
        log_collector,
        "save_risk",
        lambda risk: saved_risks.append(risk),
    )

    monkeypatch.setattr(
        log_collector,
        "process_risk",
        lambda risk: processed_risks.append(risk),
    )

    log_collector.run_collector("fake.log")

    assert len(saved_events) == 2
    assert len(processed_events) == 2
    assert saved_events[0]["level"] == "ERROR"
    assert saved_events[1]["level"] == "INFO"

    assert len(saved_risks) == 1
    assert saved_risks[0]["error_count"] == 1
    assert len(processed_risks) == 1
