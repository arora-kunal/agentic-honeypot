from fastapi import FastAPI, Header, HTTPException
import requests

from app.config import API_KEY, GUVI_CALLBACK_URL
from app.memory import get_session
from app.detector import detect_scam_confidence
from app.agent import agent_reply
from app.intelligence import extract_intelligence

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/honeypot")
def honeypot(payload: dict, x_api_key: str = Header(None)):
    # 🔐 API key validation
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

    session_id = payload.get("sessionId")
    message = payload.get("message")
    history_from_request = payload.get("conversationHistory", [])

    if not session_id or not message:
        raise HTTPException(status_code=400, detail="Invalid payload")

    # 🧠 Load or create session (isolated per sessionId)
    session = get_session(session_id)

    # 🔁 Sync conversation history if provided (GUVI compliant)
    if history_from_request:
        session["history"] = history_from_request.copy()

    # ➕ Append latest message
    session["history"].append(message)

    # 🔍 Always analyze scam confidence (background, silent)
    confidence = detect_scam_confidence(message["text"])
    session["confidence"] = max(session["confidence"], confidence)

    # 🚨 Silent agent activation (NO notification)
    if confidence >= 0.7:
        session["scam_detected"] = True
        session["agent_active"] = True

    # 🕵️ Extract intelligence ONLY from scammer messages
    if message["sender"] == "scammer":
        extract_intelligence(message["text"], session["intelligence"])

    # 🤖 Decide if agent should reply
    should_agent_reply = (
        session["agent_active"]
        and message["sender"] == "scammer"
        and (
            # First message is already a scam
            len(session["history"]) == 1
            # OR scam appeared after user already replied
            or any(m["sender"] == "user" for m in session["history"][:-1])
        )
    )

    if should_agent_reply:
        reply = agent_reply(session["history"])
        session["history"].append({
            "sender": "user",
            "text": reply
        })

        # 📡 Mandatory final callback (send ONCE)
        if (
            session["scam_detected"]
            and not session["final_callback_sent"]
            and len(session["history"]) >= 12
        ):
            callback_payload = {
                "sessionId": session_id,
                "scamDetected": True,
                "totalMessagesExchanged": len(session["history"]),
                "extractedIntelligence": session["intelligence"],
                "agentNotes": "Urgency-based financial scam with payment redirection"
            }

            try:
                requests.post(
                    GUVI_CALLBACK_URL,
                    json=callback_payload,
                    timeout=5
                )
                session["final_callback_sent"] = True
            except Exception:
                pass  # do not break conversation if callback fails

        return {
            "status": "success",
            "reply": reply
        }

    # 👤 Default: user continues chatting manually
    return {
        "status": "success",
        "reply": ""
    }