from flask import Blueprint, request, jsonify
from .config import META_VERIFY_TOKEN
from .flow import next_reply
from .whatsapp import send_text

webhook_bp = Blueprint("webhook", __name__)

@webhook_bp.get("/webhook")
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == META_VERIFY_TOKEN:
        return challenge or "", 200
    return "", 403

@webhook_bp.post("/webhook")
def incoming():
    try:
        payload = request.get_json(silent=True) or {}
        entry = (payload.get("entry") or [{}])[0]
        changes = (entry.get("changes") or [{}])[0]
        value = changes.get("value") or {}
        messages = value.get("messages") or []

        if messages:
            msg = messages[0]
            from_num = msg.get("from")  # número sin +
            txt = (msg.get("text") or {}).get("body")
            if not txt and msg.get("button"):
                txt = msg["button"].get("text")

            reply, _done = next_reply(from_num, txt or "")
            if reply:
                send_text(from_num, reply)

        # Meta requiere 200 OK rápido
        return jsonify({"status": "ok"}), 200
    except Exception as e:
        print("incoming error:", e)
        return jsonify({"status": "ok"}), 200
