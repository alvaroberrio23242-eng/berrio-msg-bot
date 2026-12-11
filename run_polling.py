"""Ejecuta el bot en local con long polling (sin tunel ni webhook)."""
import os
import time

from dotenv import load_dotenv

from app import componentes_desde_env
from canales import telegram
from core.limitador import Limitador
from core.servicio import atender


def main():
    load_dotenv()
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("Falta TELEGRAM_BOT_TOKEN en .env")
    almacen, clasificar, enviar, notificar = componentes_desde_env(os.environ)
    limitador, offset = Limitador(), 0
    print("Bot en marcha. Ctrl+C para salir.")
    while True:
        updates = telegram.obtener_updates(token, offset)
        for u in updates:
            offset = u["update_id"] + 1
            msg = telegram.parsear_update(u)
            if msg and limitador.permitir(msg.usuario_id):
                atender(msg, almacen, clasificar, enviar, notificar)
        if not updates:
            time.sleep(1)


if __name__ == "__main__":
    main()
