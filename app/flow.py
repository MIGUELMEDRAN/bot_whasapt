from dataclasses import dataclass
from typing import Dict, Optional

Step = str

@dataclass
class Session:
    step: Step
    phone: str
    first_name: Optional[str] = None
    pet_name: Optional[str] = None
    reason: Optional[str] = None
    date_iso: Optional[str] = None

class MemoryState:
    def __init__(self):
        self._sessions: Dict[str, Session] = {}
    def get(self, phone: str) -> Optional[Session]:
        return self._sessions.get(phone)
    def set(self, s: Session) -> None:
        self._sessions[s.phone] = s
    def clear(self, phone: str) -> None:
        self._sessions.pop(phone, None)

state = MemoryState()

def to_iso(candidate: str) -> Optional[str]:
    import re
    import datetime as dt
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})\s+(\d{2}):(\d{2})$", candidate.strip())
    if not m:
        return None
    y, mo, d, h, mi = map(int, m.groups())
    try:
        value = dt.datetime(y, mo, d, h, mi)
    except ValueError:
        return None
    return value.isoformat()

def next_reply(phone: str, text: str) -> tuple[str, bool]:
    t = (text or "").strip()
    s = state.get(phone)
    if not s:
        s = Session(step="WELCOME", phone=phone); state.set(s)

    if s.step == "WELCOME":
        s.step = "MENU"; state.set(s)
        return ("👋 Hola, soy el asistente de la veterinaria. ¿Qué deseas hacer?\n"
                "1) Agendar cita\n2) Registrar paciente\n3) Ver mis citas\n4) Hablar con humano", False)

    if s.step == "MENU":
        if t == "1":
            s.step = "ASK_NAME"; state.set(s)
            return ("Perfecto. ¿Cuál es tu nombre?", False)
        elif t == "2":
            s.step = "ASK_NAME"; state.set(s)
            return ("Vamos a registrarte. ¿Cuál es tu nombre?", False)
        elif t == "3":
            return ("Aún estoy aprendiendo a listar tus citas. Escribe 1 para agendar una nueva.", False)
        elif t == "4":
            state.clear(phone)
            return ("Te paso con un humano 👩‍⚕️. Por favor espera un momento.", True)
        else:
            return ("Opción no válida. Responde 1, 2, 3 o 4.", False)

    if s.step == "ASK_NAME":
        s.first_name = t.split(" ")[0] if t else ""
        s.step = "ASK_PET"; state.set(s)
        return (f"Gracias, {s.first_name}. ¿Cómo se llama tu mascota?", False)

    if s.step == "ASK_PET":
        s.pet_name = t
        s.step = "ASK_REASON"; state.set(s)
        return (f"¿Cuál es el motivo de la cita para {s.pet_name}?", False)

    if s.step == "ASK_REASON":
        s.reason = t
        s.step = "ASK_DATE"; state.set(s)
        return ("Indícame la fecha y hora deseadas (formato: 2025-10-05 15:30)", False)

    if s.step == "ASK_DATE":
        iso = to_iso(t)
        if not iso:
            return ("Formato inválido. Usa: 2025-10-05 15:30", False)
        s.date_iso = iso
        s.step = "CONFIRM"; state.set(s)
        reply = ("Confirmo tu cita:\n"
                 f"• Nombre: {s.first_name}\n"
                 f"• Mascota: {s.pet_name}\n"
                 f"• Motivo: {s.reason}\n"
                 f"• Fecha: {s.date_iso}\n"
                 "¿Está bien? Responde SI o NO.")
        return (reply, False)

    if s.step == "CONFIRM":
        if t.lower() in ("si", "sí"):
            s.step = "DONE"; state.set(s)
            return ("✅ ¡Listo! Tu cita quedó registrada. Escribe MENU para volver al inicio.", True)
        if t.lower() == "no":
            s.step = "ASK_DATE"; state.set(s)
            return ("Sin problema. Dime otra fecha y hora (YYYY-MM-DD HH:MM).", False)
        return ("Responde SI o NO, por favor.", False)

    if s.step == "DONE":
        state.clear(phone)
        return ("Escribe MENU para empezar de nuevo.", False)

    s.step = "WELCOME"; state.set(s)
    return ("Hola 👋", False)
