def analyze_incident(incident: dict, api_key: str | None = None, model: str = "gpt-4o-mini") -> str:
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            prompt = f"""Analyze this application-log incident. Separate observed facts from hypotheses.
Incident evidence: {incident}
Return: concise summary, 2-3 plausible causes, checks to validate each cause, immediate mitigation ideas, and missing evidence.
Do not claim certainty or invent telemetry."""
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role":"system","content":"You are a careful site reliability engineering assistant. Ground every claim in provided evidence."},
                    {"role":"user","content":prompt}
                ],
                temperature=0.2
            )
            return response.choices[0].message.content or "The model returned an empty response."
        except Exception as exc:
            return f"**AI API unavailable:** {exc}\n\n{rule_based_analysis(incident)}"
    return rule_based_analysis(incident)

def rule_based_analysis(incident: dict) -> str:
    message = str(incident.get("message","")).lower()
    service = incident.get("service","application")
    count = incident.get("count",1)
    if "timeout" in message or "timed out" in message:
        causes = ["The dependency may be responding slowly or not responding.",
                  "Connection-pool saturation or an overly strict timeout may be contributing."]
        checks = ["Inspect dependency latency and availability.",
                  "Review connection-pool usage, timeout settings and recent deployment changes."]
    elif "connection" in message or "refused" in message:
        causes = ["The target service may be unavailable or unreachable.",
                  "Network, DNS, firewall or connection-limit changes may be involved."]
        checks = ["Check service health and network connectivity.",
                  "Inspect DNS resolution, firewall rules and connection limits."]
    elif "memory" in message or "out of memory" in message:
        causes = ["The process may be exceeding its memory limit.",
                  "A memory leak or unusually large workload may be present."]
        checks = ["Review memory metrics around the event.",
                  "Compare workload size and memory use across recent releases."]
    else:
        causes = ["The log message indicates a recurring application error; the supplied logs alone do not establish its root cause.",
                  "A recent code, configuration or dependency change may be relevant."]
        checks = ["Inspect surrounding logs and request or trace identifiers.",
                  "Compare the incident window with deployments and dependency health."]
    return f"""### Incident assessment

**Observed evidence:** `{incident.get('message')}` occurred **{count}** time(s) in the **{service}** service. Severity assigned by CrashLens: **{incident.get('severity','Unknown')}**.

**Plausible causes (not confirmed):**
- {causes[0]}
- {causes[1]}

**Recommended checks:**
1. {checks[0]}
2. {checks[1]}

**Limitation:** This assessment is based only on the uploaded log entries. Check metrics, traces, deployment history and service health before deciding on a root cause.
"""
