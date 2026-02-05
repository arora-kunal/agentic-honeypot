from app.gemini_client import client

def detect_scam_confidence(text: str) -> float:
    prompt = f"""
You are a scam detection engine.

Return ONLY a number between 0 and 1.

0 = not scam
1 = definite scam

Message:
{text}
"""

    response = client.models.generate_content(
        model="models/gemini-3-flash-preview",
        contents=prompt
    )

    try:
        return min(max(float(response.text.strip()), 0.0), 1.0)
    except:
        return 0.0