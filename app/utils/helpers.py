from typing import Any, Dict


def merge_state(state: Dict[str, Any], updates: Dict[str, Any]) -> Dict[str, Any]:
    merged = {**state}
    for key, value in updates.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = {**merged[key], **value}
        else:
            merged[key] = value
    return merged
