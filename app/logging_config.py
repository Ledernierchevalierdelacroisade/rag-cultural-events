import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


LOG_DIR = Path("data/logs")
LOG_FILE = LOG_DIR / "rag_requests.jsonl"


def write_rag_log(log_data: dict[str, Any]) -> None:
    """
    Enregistre une requête RAG dans un fichier JSONL.

    Chaque ligne du fichier correspond à une requête indépendante.
    """
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **log_data,
    }

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(
            json.dumps(record, ensure_ascii=False) + "\n"
        )
