"""
data_manager.py
───────────────
JSON-based persistence layer.
Responses are stored as a list of dicts in DATA_FILE.
"""

import json
import os
from datetime import datetime
from config import DATA_FILE


def _load_raw() -> list[dict]:
    """Return all stored responses or empty list if file absent/corrupt."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, IOError):
        return []


def save_response(response: dict) -> None:
    """Append a single response dict (with timestamp) to the JSON file."""
    all_responses = _load_raw()
    response["submitted_at"] = datetime.now().isoformat(timespec="seconds")
    all_responses.append(response)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(all_responses, f, ensure_ascii=False, indent=2)


def load_all_responses() -> list[dict]:
    """Public accessor — returns list of response dicts."""
    return _load_raw()


def aggregate_choice(key: str) -> dict[str, int]:
    """
    Count how many times each option was chosen for a given question key.
    Works for both single-choice (str) and multiple-choice (list) values.
    """
    responses = _load_raw()
    counts: dict[str, int] = {}
    for resp in responses:
        value = resp.get(key)
        if value is None:
            continue
        items = value if isinstance(value, list) else [value]
        for item in items:
            counts[item] = counts.get(item, 0) + 1
    return counts


def total_responses() -> int:
    return len(_load_raw())