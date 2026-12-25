import re
import pandas as pd

PATTERNS = [
    re.compile(r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})(?:[.,]\d+)?\s+(?P<level>TRACE|DEBUG|INFO|WARN|WARNING|ERROR|CRITICAL|FATAL)\s+(?:\[(?P<bracket_service>[^\]]+)\]\s+)?(?P<message>.*)$", re.I),
    re.compile(r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})(?:[.,]\d+)?\s+\[(?P<level>TRACE|DEBUG|INFO|WARN|WARNING|ERROR|CRITICAL|FATAL)\]\s+(?P<message>.*)$", re.I),
]
def parse_logs(raw: str) -> pd.DataFrame:
    rows = []
    for line_no, line in enumerate(raw.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        match = next((p.match(line) for p in PATTERNS if p.match(line)), None)
        if match:
            data = match.groupdict()
            timestamp = pd.to_datetime(data["timestamp"], errors="coerce")
            level = data["level"].upper()
            if level == "WARN": level = "WARNING"
            if level == "FATAL": level = "CRITICAL"
            service = data.get("bracket_service") or infer_service(data["message"])
            message = data["message"].strip()
        else:
            # Keep unstructured lines visible rather than silently dropping them.
            timestamp, level, service, message = pd.NaT, "UNKNOWN", "unknown", line
        rows.append({"line": line_no, "timestamp": timestamp, "level": level,
                     "service": service, "message": message, "raw": line})
    df = pd.DataFrame(rows)
    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    return df

def infer_service(message: str) -> str:
    low = message.lower()
    for key in ["database", "db", "payment", "auth", "api", "worker", "cache", "frontend"]:
        if key in low:
            return key
    return "application"
