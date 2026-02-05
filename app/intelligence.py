import re

def extract_intelligence(text: str, store: dict):
    upi = re.findall(r"[a-zA-Z0-9.\-_]{2,}@[a-zA-Z]{2,}", text)
    phone = re.findall(r"\+91\d{10}", text)
    links = re.findall(r"https?://\S+", text)

    store["upiIds"].extend(upi)
    store["phoneNumbers"].extend(phone)
    store["phishingLinks"].extend(links)

    keywords = ["urgent", "immediately", "blocked", "verify", "suspend"]
    for k in keywords:
        if k in text.lower():
            store["suspiciousKeywords"].append(k)