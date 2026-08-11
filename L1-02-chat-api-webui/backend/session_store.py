from typing import Dict, List

sessions: Dict[str, List[dict]] = {}


def get_history(session_id: str) -> List[dict]:
    return sessions.get(session_id, [])


def add_message(session_id: str, role: str, content: str):
    if session_id not in sessions:
        sessions[session_id] = []

    sessions[session_id].append({
        "role": role,
        "content": content
    })


def clear_history(session_id: str):
    sessions.pop(session_id, None)