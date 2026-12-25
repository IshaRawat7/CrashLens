import re
from datetime import datetime, timezone


LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})"
    r"\s+(?P<level>TRACE|DEBUG|INFO|WARN|WARNING|ERROR|CRITICAL)"
    r"\s+(?P<service>[\w.-]+)"
    r"\s+(?P<message>.*)$",
    re.IGNORECASE
)


def parse_live_line(line):
    line = line.strip()

    if not line:
        return None

    match = LOG_PATTERN.match(line)

    if match:
        data = match.groupdict()

        level = data["level"].upper()
        if level == "WARNING":
            level = "WARN"

        return {
            "timestamp": data["timestamp"],
            "level": level,
            "service": data["service"],
            "message": data["message"],
            "source": "live"
        }

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": "UNKNOWN",
        "service": "unknown",
        "message": line,
        "source": "live"
    }