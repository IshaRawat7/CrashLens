import re
import pandas as pd

def normalize_message(message: str) -> str:
    text = message.lower()
    text = re.sub(r"\b[0-9a-f]{8}-[0-9a-f-]{27,}\b", "<id>", text)
    text = re.sub(r"\b\d+(?:\.\d+)?\b", "<n>", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:180]

def group_incidents(df: pd.DataFrame) -> pd.DataFrame:
    errors = df[df["level"].isin(["ERROR", "CRITICAL"])].copy()
    if errors.empty:
        return pd.DataFrame(columns=["message","service","count","severity","first_seen","last_seen"])
    errors["fingerprint"] = errors["message"].map(normalize_message)
    grouped = []
    for (service, fingerprint), group in errors.groupby(["service","fingerprint"]):
        count = len(group)
        severity = "High" if count >= 3 or group["level"].eq("CRITICAL").any() else "Medium"
        times = group["timestamp"].dropna()
        grouped.append({
            "message": group["message"].iloc[0],
            "service": service,
            "count": count,
            "severity": severity,
            "first_seen": str(times.min()) if not times.empty else "Unknown",
            "last_seen": str(times.max()) if not times.empty else "Unknown",
            "fingerprint": fingerprint
        })
    return pd.DataFrame(grouped).sort_values(["count","severity"], ascending=[False, True]).reset_index(drop=True)
