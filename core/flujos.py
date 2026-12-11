"""Flujos de conversacion por reglas. Funcion pura: sin red, sin IA, facil de probar."""
import copy

INTENCIONES = {
    "ventas": "Ventas y precios",
    "soporte": "Soporte",
    "agenda": "Agendar una cita",
    "humano": "Hablar con una persona",
}
NUMEROS = {"1": "ventas", "2": "soporte", "3": "agenda", "4": "humano"}
PREGUNTAS = {
    "ventas": "¿Qué producto o servicio te interesa?",
    "soporte": "¿Qué problema tienes? Cuéntamelo en pocas palabras.",
    "agenda": "¿Qué día y hora prefieres para la cita?",
}
MENU = (
    "Hola, soy el asistente virtual. ¿En qué te ayudo?\n"
    "1) Ventas y precios\n2) Soporte\n3) Agendar una cita\n4) Hablar con una persona\n"
    "Responde con un número o cuéntame qué necesitas."
)
RESET = {"/start", "/menu", "menu", "menú", "reiniciar"}
MAX_TEXTO = 500
MAX_NOMBRE = 60


def estado_inicial():
    return {"paso": "menu", "intencion": None, "datos": {}}


def _derivar(estado, nombre, detalle):
    estado["paso"] = "fin"
    derivacion = {"intencion": estado["intencion"], "nombre": nombre, "detalle": detalle}
    return derivacion


def procesar(estado, texto, clasificar):
    """Devuelve (estado_nuevo, respuestas, derivacion_o_None). No modifica `estado`."""
    texto = (texto or "").strip()[:MAX_TEXTO]
    if not texto:
        return estado, [], None
    if texto.lower() in RESET:
        return estado_inicial(), [MENU], None

    e = copy.deepcopy(estado)
    paso = e.get("paso", "menu")

    if paso == "menu":
        intencion = NUMEROS.get(texto) or clasificar(texto)
        if intencion not in INTENCIONES:
            return estado_inicial(), ["No te entendí. " + MENU], None
        e["intencion"] = intencion
        if intencion == "humano":
            d = _derivar(e, "", "")
            return e, ["Listo, una persona del equipo te contactará por este chat."], d
        e["paso"] = "nombre"
        return e, ["¿Cómo te llamas?"], None

    if paso == "nombre":
        if len(texto) > MAX_NOMBRE:
            return e, ["Dime solo tu nombre, por favor."], None
        e["datos"]["nombre"] = texto
        e["paso"] = "detalle"
        return e, [PREGUNTAS[e["intencion"]]], None

    if paso == "detalle":
        nombre = e["datos"].get("nombre", "")
        d = _derivar(e, nombre, texto)
        tema = INTENCIONES[e["intencion"]]
        return e, [f"Gracias, {nombre}. Pasé tu consulta ({tema}) al equipo y te responderán por aquí. Escribe /menu si necesitas algo más."], d

    return e, ["Tu consulta ya fue derivada. Escribe /menu para empezar otra."], None
