import os
import requests

from dotenv import load_dotenv
from database.db_manager import save_alert

load_dotenv()


def send_webhook(title, message, severity):
    webhook_url = os.getenv("ALERT_WEBHOOK_URL")

    if not webhook_url:
        return False

    payload = {
        "content": (
            f"**CrashLens AI — {severity} ALERT**\n"
            f"**{title}**\n{message}"
        )
    }

    try:
        response = requests.post(
            webhook_url,
            json=payload,
            timeout=5
        )
        response.raise_for_status()
        return True

    except requests.RequestException as exc:
        print(f"Webhook delivery failed: {exc}")
        return False


def create_alert(severity, title, message):
    save_alert(severity, title, message)
    send_webhook(title, message, severity)


def process_event(event):
    level = event.get("level", "UNKNOWN").upper()

    if level == "CRITICAL":
        create_alert(
            "CRITICAL",
            "Critical application event",
            f"{event.get('service')}: {event.get('message')}"
        )

    elif level == "ERROR":
        print(
            f"[ERROR] {event.get('service')}: "
            f"{event.get('message')}"
        )


def process_risk(risk):
    if risk["level"] == "HIGH":
        create_alert(
            "HIGH",
            "High system risk detected",
            (
                f"Risk score: {risk['score']}/100 | "
                f"CPU: {risk['cpu']}% | "
                f"Memory: {risk['memory']}% | "
                f"Recent errors: {risk['error_count']}"
            )
        )