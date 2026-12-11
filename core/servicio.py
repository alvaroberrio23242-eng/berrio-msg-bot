from dataclasses import dataclass

from core.flujos import estado_inicial, procesar


@dataclass(frozen=True)
class Mensaje:
    canal: str
    usuario_id: str
    texto: str


def atender(msg, almacen, clasificar, enviar, notificar=None):
    """Orquesta: carga estado, aplica el flujo, guarda, responde y registra la derivacion."""
    estado = almacen.cargar(msg.canal, msg.usuario_id) or estado_inicial()
    nuevo, respuestas, derivacion = procesar(estado, msg.texto, clasificar)
    almacen.guardar(msg.canal, msg.usuario_id, nuevo)
    for r in respuestas:
        enviar(msg.usuario_id, r)
    if derivacion:
        almacen.registrar_derivacion(msg.canal, msg.usuario_id, derivacion)
        if notificar:
            notificar(msg, derivacion)
    return respuestas
