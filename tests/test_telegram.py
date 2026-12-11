import requests

from canales import telegram


def upd(texto="hola", chat=5):
    return {"update_id": 1, "message": {"text": texto, "chat": {"id": chat}}}


def test_parsear_update():
    m = telegram.parsear_update(upd("hola", 5))
    assert (m.canal, m.usuario_id, m.texto) == ("telegram", "5", "hola")


def test_parsear_ignora_lo_que_no_es_texto():
    assert telegram.parsear_update(None) is None
    assert telegram.parsear_update({"message": {"chat": {"id": 1}}}) is None
    assert telegram.parsear_update({"edited_message": {}}) is None


def test_enviar_ok_y_error_sin_filtrar_token():
    class R:
        status_code = 200

    assert telegram.enviar("TOKEN", 1, "hola", post=lambda *a, **k: R()) is True

    def falla(*a, **k):
        raise requests.ConnectionError("https://api.telegram.org/botTOKEN/sendMessage")

    assert telegram.enviar("TOKEN", 1, "hola", post=falla) is False


def test_obtener_updates():
    class R:
        status_code = 200

        def json(self):
            return {"result": [upd()]}

    assert len(telegram.obtener_updates("T", 0, get=lambda *a, **k: R())) == 1

    def falla(*a, **k):
        raise requests.Timeout()

    assert telegram.obtener_updates("T", 0, get=falla) == []
