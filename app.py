import hmac
import os

from flask import Flask, jsonify, request

from canales import telegram
from canales import whatsapp as canal_whatsapp
from core.almacen import Almacen
from core.clasificador import crear_clasificador
from core.flujos import INTENCIONES
from core.limitador import Limitador
from core.servicio import atender


def crear_app(almacen, clasificar, enviar, secreto, limitador=None, notificar=None, config_whatsapp=None):
    app = Flask(__name__)
    limitador = limitador or Limitador()

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.post("/webhook/telegram")
    def webhook_telegram():
        if not secreto:
            return jsonify(error="webhook desactivado"), 503
        recibido = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if not hmac.compare_digest(recibido.encode(), secreto.encode()):
            return jsonify(error="no autorizado"), 403
        msg = telegram.parsear_update(request.get_json(silent=True))
        if msg and limitador.permitir(msg.usuario_id):
            atender(msg, almacen, clasificar, enviar, notificar)
        return jsonify(ok=True)

    if config_whatsapp:
        canal_whatsapp.registrar(app, config_whatsapp, almacen, clasificar, limitador, notificar)

    return app


def componentes_desde_env(env):
    token = env.get("TELEGRAM_BOT_TOKEN", "")
    ruta = env.get("DB_PATH", "data/bot.db")
    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    clasificar = crear_clasificador(env.get("GOOGLE_API_KEY"), env.get("GEMINI_MODEL"))

    def enviar(usuario_id, texto):
        return telegram.enviar(token, usuario_id, texto)

    operador = env.get("OPERADOR_CHAT_ID")

    def notificar(msg, d):
        if operador:
            tema = INTENCIONES.get(d["intencion"], d["intencion"])
            enviar(operador, f"Nueva derivación ({msg.canal})\nTema: {tema}\nNombre: {d['nombre']}\nDetalle: {d['detalle']}\nChat: {msg.usuario_id}")

    return Almacen(ruta), clasificar, enviar, notificar


def app_desde_env(env=os.environ):
    almacen, clasificar, enviar, notificar = componentes_desde_env(env)
    return crear_app(almacen, clasificar, enviar, env.get("TELEGRAM_WEBHOOK_SECRET", ""), notificar=notificar, config_whatsapp=canal_whatsapp.config_desde_env(env))
