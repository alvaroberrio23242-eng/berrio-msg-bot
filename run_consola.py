"""Chat por consola para probar los flujos sin Telegram ni red."""
from core.almacen import Almacen
from core.clasificador import crear_clasificador
from core.servicio import Mensaje, atender


def chatear(leer=input, escribir=print, almacen=None, clasificar=None):
    almacen = almacen or Almacen()
    clasificar = clasificar or crear_clasificador()

    def enviar(usuario_id, texto):
        escribir("Bot: " + texto)

    def notificar(msg, derivacion):
        escribir("[derivacion registrada] " + str(derivacion))

    escribir("Chat de consola. Escribe 'salir' para terminar.")
    while True:
        try:
            texto = leer("Tu: ")
        except (EOFError, KeyboardInterrupt):
            break
        if texto.strip().lower() == "salir":
            break
        atender(Mensaje("consola", "local", texto), almacen, clasificar, enviar, notificar)


if __name__ == "__main__":
    chatear()
