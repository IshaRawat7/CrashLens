# CrashLens AI

A lightweight application-log monitoring and AI-assisted incident investigation dashboard.

## Features
- Upload `.log` or `.txt` files.
- Parse timestamp, severity, service and message.
- Group recurring ERROR/CRITICAL events into incidents.
- Detect unusual event-volume minutes using a robust median/MAD threshold.
- Investigate incidents with an optional OpenAI API key; without a key, deterministic rule-based guidance is available.
- Explore severity charts, event timeline and raw logs; export parsed events to CSV.

## Run on macOS (including Apple Silicon)

Open Terminal in this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local URL, normally http://localhost:8501.

## Optional AI setup
You can paste an OpenAI API key into the app's sidebar. Alternatively, copy `.env.example` to `.env` and configure your preferred secret-management approach. The app currently accepts the key in the sidebar; it does not automatically load `.env`.

Without a key, the app still performs parsing, grouping, anomaly detection and rule-based incident analysis.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Supported log format

```text
2026-12-15 10:01:02 ERROR [database] Database connection timeout
2026-12-15 10:01:03 WARNING [api] Request took 4.2 seconds
```

Unrecognized lines are retained as `UNKNOWN` events so they are not silently discarded.

## Limitations
- This is a prototype for uploaded logs, not a live production monitoring agent.
- The anomaly detector flags unusual event-volume minutes; it does not predict future failures.
- AI explanations are hypotheses and must be validated against metrics, traces and deployment history.
- Parser supports common timestamp/severity formats; adapt it for your application's logging format.

## Suggested next improvements
1. Add structured JSON log parsing.
2. Add persistent incident history with SQLite/PostgreSQL.
3. Add real-time log ingestion.
4. Add service-level latency metrics and alerting.
5. Add authentication and multi-user workspaces.
