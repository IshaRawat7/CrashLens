import psutil


def calculate_risk(error_count, cpu_percent=None, memory_percent=None):
    if cpu_percent is None:
        cpu_percent = psutil.cpu_percent(interval=0.2)

    if memory_percent is None:
        memory_percent = psutil.virtual_memory().percent

    # Error contribution: maximum 50 points.
    error_score = min(error_count * 5, 50)

    # CPU contribution: maximum 25 points.
    cpu_score = min(max(cpu_percent - 50, 0) * 0.5, 25)

    # Memory contribution: maximum 25 points.
    memory_score = min(max(memory_percent - 60, 0) * 0.625, 25)

    score = round(
        min(error_score + cpu_score + memory_score, 100),
        2
    )

    if score >= 70:
        level = "HIGH"
    elif score >= 35:
        level = "MEDIUM"
    else:
        level = "LOW"

    return {
        "score": score,
        "level": level,
        "cpu": round(cpu_percent, 2),
        "memory": round(memory_percent, 2),
        "error_count": error_count
    }