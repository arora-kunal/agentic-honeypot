SESSIONS = {}

def get_session(session_id: str):
    if not session_id:
        raise ValueError("sessionId is required")

    if session_id not in SESSIONS:
        SESSIONS[session_id] = {
            "history": [],
            "scam_detected": False,
            "agent_active": False,
            "confidence": 0.0,
            "final_callback_sent": False,
            "intelligence": {
                "bankAccounts": [],
                "upiIds": [],
                "phishingLinks": [],
                "phoneNumbers": [],
                "suspiciousKeywords": []
            }
        }
    return SESSIONS[session_id]