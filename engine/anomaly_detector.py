import pandas as pd

def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    valid = df.dropna(subset=["timestamp"]).copy()
    if len(valid) < 5:
        return pd.DataFrame(columns=["minute","events","baseline","deviation"])
    counts = valid.set_index("timestamp").resample("1min").size().rename("events")
    median = float(counts.median())
    mad = float((counts - median).abs().median())
    # Robust threshold; if MAD is zero, use a conservative floor.
    threshold = median + max(3.0 * 1.4826 * mad, 3.0)
    result = counts[counts > threshold].reset_index()
    result.columns = ["minute","events"]
    result["baseline"] = round(median, 2)
    result["deviation"] = (result["events"] - median).round(2)
    return result.sort_values("minute", ascending=False).reset_index(drop=True)
