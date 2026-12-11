import hashlib
import hmac
import json

import requests

from app import crear_app
from canales import whatsapp
from core.almacen import Almacen
from core.limitador import Limitador


class R:
    def __init__(self, status=200):
        self.status_code = status


def firmar(cuerpo, secreto="sec"):
    return "sha256=" + hmac.new(secreto.encode(), cuerpo, hashlib.sha256).hexdigest()


def carga(texto="hola", origen="573000000000", tipo="text"):
    msg = {"from": origen, "id": "wamid.1", "type": tipo}
    if tipo == "text":
        msg["text"] = {"body": texto}
    return {"object": "whatsapp_business_account", "entry": [{"id": "1", "changes": [{"field": "messages", "value": {"messages": [msg]}}]}]}


def hacer(cfg=None, limitador=None):
    enviados, avisos = [], []

    def post(url, headers=None, json=None, timeout=None):
        enviados.append((url, headers, json))
        return R()

    base = {"verify_token": "vt", "app_secret": "sec", "token": "tok", "phone_id": "123", "version": "vX", "post": post}
    base.update(cfg or {})
    app = crear_app(Almacen(), lambda t: None, lambda u, t: None, "x", limitador=limitador, notificar=lambda m, d: avisos.append(d), config_whatsapp=base)
    return app.test_client(), enviados, avisos


def enviar_post(c, payload, secreto="sec"):
    cuerpo = json.dumps(payload).encode()
    return c.post("/webhook/whatsapp", data=cuerpo, content_type="application/json", headers={"X-Hub-Signature-256": firmar(cuerpo, secreto)})


def test_firma_valida_y_alterada():
    c = b'{"a":1}'
    assert whatsapp.firma_valida(c, firmar(c), "sec") is True
    assert whatsapp.firma_valida(c + b" ", firmar(c), "sec") is False
    assert whatsapp.firma_valida(c, firmar(c, "otro"), "sec") is False


def test_firma_rechaza_sin_secreto_o_cabecera():
    c = b"{}"
    assert whatsapp.firma_valida(c, firmar(c), "") is False
    assert whatsapp.firma_valida(c, "", "sec") is False
    assert whatsapp.firma_valida(c, "abc", "sec") is False


def test_parsear_texto():
    m = whatsapp.parsear_mensajes(carga("hola", "57300"))
    assert len(m) == 1 and (m[0].canal, m[0].usuario_id, m[0].texto) == ("whatsapp", "57300", "hola")


def test_parsear_ignora_imagen_y_estados():
    assert whatsapp.parsear_mensajes(carga(tipo="image")) == []
    estados = {"entry": [{"changes": [{"field": "messages", "value": {"statuses": [{"id": "x", "status": "sent"}]}}]}]}
    assert whatsapp.parsear_mensajes(estados) == []


def test_parsear_payload_raro():
    for raro in (None, [], "x", {"entry": "x"}, {"entry": [None, 5]}, {"entry": [{"changes": [{"field": "otro"}]}]}):
        assert whatsapp.parsear_mensajes(raro) == []


def test_enviar_ok_y_cuerpo():
    vistos = []

    def post(url, headers=None, json=None, timeout=None):
        vistos.append((url, headers, json))
        return R()

    assert whatsapp.enviar("tok", "123", "vX", "57300", "hola", post=post) is True
    url, headers, cuerpo = vistos[0]
    assert url == "https://graph.facebook.com/vX/123/messages"
    assert headers["Authorization"] == "Bearer tok"
    assert cuerpo == {"messaging_product": "whatsapp", "to": "57300", "type": "text", "text": {"body": "hola"}}


def test_enviar_sin_configuracion_no_llama_red():
    llamadas = []
    post = lambda *a, **k: llamadas.append(1)
    assert whatsapp.enviar("", "123", "vX", "1", "x", post=post) is False
    assert whatsapp.enviar("t", "", "vX", "1", "x", post=post) is False
    assert whatsapp.enviar("t", "123", "", "1", "x", post=post) is False
    assert llamadas == []


def test_enviar_error_de_red():
    def falla(*a, **k):
        raise requests.ConnectionError("https://graph.facebook.com/vX/123/messages tok")

    assert whatsapp.enviar("tok", "123", "vX", "1", "x", post=falla) is False


def test_handshake_ok():
    c, _, _ = hacer()
    r = c.get("/webhook/whatsapp?hub.mode=subscribe&hub.verify_token=vt&hub.challenge=1158201444")
    assert r.status_code == 200 and r.get_data(as_text=True) == "1158201444"


def test_handshake_token_incorrecto():
    c, _, _ = hacer()
    assert c.get("/webhook/whatsapp?hub.mode=subscribe&hub.verify_token=mal&hub.challenge=1").status_code == 403
    assert c.get("/webhook/whatsapp?hub.verify_token=vt&hub.challenge=1").status_code == 403


def test_sin_config_no_existe_ruta():
    app = crear_app(Almacen(), lambda t: None, lambda u, t: None, "x")
    assert app.test_client().get("/webhook/whatsapp").status_code == 404


def test_post_firma_invalida():
    c, enviados, _ = hacer()
    cuerpo = json.dumps(carga()).encode()
    assert c.post("/webhook/whatsapp", data=cuerpo, content_type="application/json").status_code == 401
    assert enviar_post(c, carga(), secreto="otro").status_code == 401
    assert enviados == []


def test_post_sin_app_secret_503():
    c, enviados, _ = hacer(cfg={"app_secret": ""})
    assert enviar_post(c, carga(), secreto="").status_code == 503
    assert enviados == []


def test_conversacion_completa():
    c, enviados, avisos = hacer()
    for t in ("hola", "1", "Ana", "Quiero cotizar 10 licencias"):
        assert enviar_post(c, carga(t)).status_code == 200
    assert enviados[0][2]["to"] == "573000000000" and "No te entendí" in enviados[0][2]["text"]["body"]
    assert "Ana" in enviados[-1][2]["text"]["body"]
    assert len(avisos) == 1 and avisos[0]["nombre"] == "Ana"


def test_ignora_no_texto():
    c, enviados, _ = hacer()
    assert enviar_post(c, carga(tipo="image")).status_code == 200
    assert enviados == []


def test_limitador_corta_el_spam():
    c, enviados, _ = hacer(limitador=Limitador(maximo=1))
    enviar_post(c, carga("1"))
    antes = len(enviados)
    enviar_post(c, carga("1"))
    assert len(enviados) == antes
