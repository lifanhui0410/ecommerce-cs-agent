import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any


AUDIT_LOG_PATH = Path(os.getenv("AUDIT_LOG_PATH", "storage/audit/audit.log"))


def write_audit_log(event_type: str, payload: Dict[str, Any]):
    AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    record = {
        "timestamp": datetime.now().isoformat(),
        "event_type": event_type,
        "payload": payload
    }

    with AUDIT_LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")