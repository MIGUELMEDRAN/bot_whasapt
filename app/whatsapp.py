import requests
from .config import META_ACCESS_TOKEN, WHATSAPP_PHONE_NUMBER_ID, GRAPH_VERSION

def send_text(to: str, body: str) -> None:
    """
    En Cloud API, `to` es el número **sin +** y con código de país.
    """
    url = f"https://graph.facebook.com/{GRAPH_VERSION}/{WHATSAPP_PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {META_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": body},
    }
    resp = requests.post(url, headers=headers, json=data, timeout=20)
    try:
        resp.raise_for_status()
    except Exception as e:
        # Log mínimo; en proyecto real usar logger
        print("Error enviando mensaje:", e, resp.text)
