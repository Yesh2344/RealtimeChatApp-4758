import json
from typing import Any, Dict

def json_safe_load(data: str) -> Dict[str, Any]:
    """
    Safely parse a JSON string into a dictionary.
    Returns an empty dict if parsing fails.
    """
    try:
        return json.loads(data)
    except json.JSONDecodeError:
        return {}