"""Adaptador de WhatsApp Cloud API: handshake, firma HMAC, parseo y envio.
Probado solo con cargas simuladas, nunca contra la API real."""
import hashlib
import hmac
import json

import requests
from flask import Response, jsonify, request

from core.servicio import Mensaje, atender

GRAPH = "https://graph.facebook.com/{version}/{phone_id}/messages"


def config_desde_env(env):
    if not (env.get("WHATSAPP_VERIFY_TOKEN") or env.get("WHATSAPP_APP_SECRET")):
        return None
    return {
        "verify_token": env.get("WHATSAPP_VERIFY_TOKEN", ""),
        "app_secret": env.get("WHATSAPP_APP_SECRET", ""),
        "token": env.get("WHATSAPP_ACCESS_TOKEN", ""),
        "phone_id": env.get("WHATSAPP_PHONE_NUMBER_ID", ""),
        "version": env.get("WHATSAPP_API_VERSION", ""),
    }


def firma_valida(cuerpo, cabecera, app_secret):
    if not app_secret or not cabecera or not cabecera.startswith("sha256="):
        return False
    esperado = hmac.new(app_secret.encode(), cuerpo, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperado.encode(), cabecera[7:].encode())


def _lista(x):
    return x if isinstance(x, list) else []


def _dic(x):
    return x if isinstance(x, dict) else {}


def parsear_mensajes(payload):
    salida = []
    for entry in _lista(_dic(payload).get("entry")):
        for change in _lista(_dic(entry).get("changes")):
            change = _dic(change)
            if change.get("field") != "messages":
                continue
            for m in _lista(_dic(change.get("value")).get("messages")):
                m = _dic(m)
                texto = _dic(m.get("text")).get("body")
                origen = m.get("from")
                if m.get("type") == "text" and isinstance(texto, str) and origen:
                    salida.append(Mensaje("whatsapp", str(origen), texto))
    return salida


def enviar(token, phone_id, version, destino, texto, post=requests.post):
    if not (token and phone_id and version):
        return False
    try:
        r = post(
            GRAPH.format(version=version, phone_id=phone_id),
            headers={"Authorization": "Bearer " + token},
            json={"messaging_product": "whatsapp", "to": destino, "type": "text", "text": {"body": texto}},
            timeout=10,
        )
        return r.status_code == 200
    except requests.RequestException:
        return False


def registrar(app, cfg, almacen, clasificar, limitador, notificar=None):
    post = cfg.get("post", requests.post)

    def responder(destino, texto):
        return enviar(cfg.get("token"), cfg.get("phone_id"), cfg.get("version"), destino, texto, post=post)

    @app.get("/webhook/whatsapp")
    def whatsapp_verificar():
        esperado = cfg.get("verify_token", "")
        if not esperado:
            return jsonify(error="webhook desactivado"), 503
        recibido = request.args.get("hub.verify_token", "")
        if request.args.get("hub.mode") == "subscribe" and hmac.compare_digest(recibido.encode(), esperado.encode()):
            return Response(request.args.get("hub.challenge", ""), status=200, mimetype="text/plain")
        return jsonify(error="no autorizado"), 403

    @app.post("/webhook/whatsapp")
    def whatsapp_recibir():
        secreto = cfg.get("app_secret", "")
        if not secreto:
            return jsonify(error="webhook desactivado"), 503
        cuerpo = request.get_data()
        if not firma_valida(cuerpo, request.headers.get("X-Hub-Signature-256", ""), secreto):
            return jsonify(error="firma invalida"), 401
        try:
            payload = json.loads(cuerpo)
        except ValueError:
            return jsonify(error="json invalido"), 400
        for msg in parsear_mensajes(payload):
            if limitador.permitir("whatsapp:" + msg.usuario_id):
                atender(msg, almacen, clasificar, responder, notificar)
        return jsonify(ok=True)
