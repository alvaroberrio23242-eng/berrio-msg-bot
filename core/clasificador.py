"""Clasifica la intencion. Primero reglas; si no hay coincidencia y hay clave, Gemini.
Gemini solo puede devolver una etiqueta valida: cualquier otra salida se descarta."""
import re

import requests

from core.flujos import INTENCIONES

PALABRAS = {
    "humano": ("persona", "asesor", "humano", "agente", "llamar"),
    "agenda": ("cita", "agendar", "reservar", "reserva", "turno"),
    "soporte": ("ayuda", "error", "problema", "falla", "no funciona", "reclamo", "soporte"),
    "ventas": ("precio", "costo", "cotiz", "comprar", "planes", "tarifa", "venta"),
}
URL = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
PROMPT = (
    "Clasifica el mensaje de un cliente en UNA etiqueta: ventas, soporte, agenda, humano o ninguna. "
    "Responde solo la etiqueta.\nMensaje: {texto}"
)


def por_reglas(texto):
    t = texto.lower()
    for intencion, palabras in PALABRAS.items():
        if any(p in t for p in palabras):
            return intencion
    return None


def por_gemini(texto, clave, modelo, post=requests.post):
    try:
        r = post(
            URL.format(modelo=modelo),
            headers={"x-goog-api-key": clave},
            json={
                "contents": [{"parts": [{"text": PROMPT.format(texto=texto)}]}],
                "generationConfig": {"temperature": 0},
            },
            timeout=10,
        )
        if r.status_code != 200:
            return None
        salida = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        etiqueta = re.sub(r"[^a-z]", "", salida.lower())
        return etiqueta if etiqueta in INTENCIONES else None
    except Exception:
        return None


def crear_clasificador(clave=None, modelo=None, post=requests.post):
    def clasificar(texto):
        return por_reglas(texto) or (por_gemini(texto, clave, modelo, post) if clave and modelo else None)

    return clasificar
