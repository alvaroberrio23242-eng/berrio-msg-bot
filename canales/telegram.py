"""Adaptador de Telegram: convierte updates a Mensaje y envia respuestas. Sin logs del token."""
import requests

from core.servicio import Mensaje

API = "https://api.telegram.org/bot{token}/{metodo}"


def parsear_update(update):
    m = (update or {}).get("message") or {}
    texto = m.get("text")
    chat = (m.get("chat") or {}).get("id")
    if not isinstance(texto, str) or chat is None:
        return None
    return Mensaje("telegram", str(chat), texto)


def enviar(token, chat_id, texto, post=requests.post):
    try:
        r = post(API.format(token=token, metodo="sendMessage"), json={"chat_id": chat_id, "text": texto}, timeout=10)
        return r.status_code == 200
    except requests.RequestException:
        return False


def obtener_updates(token, offset, get=requests.get):
    try:
        r = get(API.format(token=token, metodo="getUpdates"), params={"offset": offset, "timeout": 25}, timeout=35)
        return r.json().get("result", []) if r.status_code == 200 else []
    except (requests.RequestException, ValueError):
        return []
