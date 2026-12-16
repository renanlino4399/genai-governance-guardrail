import json
from datetime import datetime, timezone

LOG_FILE = "audit_log.jsonl"

def log_event(event_type: str, status: str, details: dict):
    entry = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "status": status,
        "details": details
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
