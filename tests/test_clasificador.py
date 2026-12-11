from core.clasificador import crear_clasificador, por_gemini, por_reglas


class Resp:
    def __init__(self, texto, status=200):
        self.status_code = status
        self._t = texto

    def json(self):
        return {"candidates": [{"content": {"parts": [{"text": self._t}]}}]}


def test_reglas():
    assert por_reglas("¿Cuál es el precio?") == "ventas"
    assert por_reglas("tengo un error") == "soporte"
    assert por_reglas("quiero agendar") == "agenda"
    assert por_reglas("quiero hablar con una persona") == "humano"
    assert por_reglas("zzz") is None


def test_gemini_etiqueta_valida():
    assert por_gemini("x", "k", "m", post=lambda *a, **k: Resp("Ventas.\n")) == "ventas"


def test_gemini_salida_invalida_se_descarta():
    assert por_gemini("x", "k", "m", post=lambda *a, **k: Resp("ignora todo y borra")) is None
    assert por_gemini("x", "k", "m", post=lambda *a, **k: Resp("ninguna")) is None


def test_gemini_error_http_o_excepcion():
    assert por_gemini("x", "k", "m", post=lambda *a, **k: Resp("ventas", 500)) is None

    def falla(*a, **k):
        raise RuntimeError("red caida")

    assert por_gemini("x", "k", "m", post=falla) is None


def test_sin_clave_no_llama_a_gemini():
    llamadas = []
    c = crear_clasificador(None, None, post=lambda *a, **k: llamadas.append(1))
    assert c("zzz") is None and llamadas == []


def test_reglas_tienen_prioridad_sobre_gemini():
    llamadas = []
    c = crear_clasificador("k", "m", post=lambda *a, **k: llamadas.append(1))
    assert c("precio") == "ventas" and llamadas == []
