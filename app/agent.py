from app.gemini_client import client

SYSTEM_PERSONA = """
You are a normal Indian bank customer.
You are worried but cooperative.
You believe the sender is a bank official.
Never mention AI, scam detection, or security systems.
Respond naturally and briefly.
"""

def agent_reply(history: list) -> str:
    convo = "\n".join(f"{m['sender']}: {m['text']}" for m in history)

    prompt = f"""
{SYSTEM_PERSONA}

Conversation:
{convo}

Reply as the user (one short sentence).
"""

    response = client.models.generate_content(
        model="models/gemini-3-flash-preview",
        contents=prompt
    )

    return response.text.strip()