from app import crear_app
from core.almacen import Almacen
from core.limitador import Limitador

H = {"X-Telegram-Bot-Api-Secret-Token": "secreto"}


def hacer(secreto="secreto", limitador=None):
    enviados, avisos = [], []
    app = crear_app(
        Almacen(), lambda t: None, lambda uid, txt: enviados.append((uid, txt)), secreto,
        limitador=limitador, notificar=lambda m, d: avisos.append(d),
    )
    return app.test_client(), enviados, avisos


def upd(texto, chat=7):
    return {"update_id": 1, "message": {"text": texto, "chat": {"id": chat}}}


def test_health():
    c, _, _ = hacer()
    assert c.get("/health").get_json() == {"status": "ok"}


def test_webhook_desactivado_sin_secreto():
    c, _, _ = hacer(secreto="")
    assert c.post("/webhook/telegram", json=upd("hola"), headers=H).status_code == 503


def test_webhook_rechaza_secreto_incorrecto():
    c, enviados, _ = hacer()
    assert c.post("/webhook/telegram", json=upd("hola")).status_code == 403
    assert c.post("/webhook/telegram", json=upd("hola"), headers={"X-Telegram-Bot-Api-Secret-Token": "otro"}).status_code == 403
    assert enviados == []


def test_conversacion_completa_por_webhook():
    c, enviados, avisos = hacer()
    for t in ("hola", "1", "Ana", "Quiero cotizar 10 licencias"):
        assert c.post("/webhook/telegram", json=upd(t), headers=H).status_code == 200
    assert enviados[0][0] == "7" and "No te entendí" in enviados[0][1]
    assert "Ana" in enviados[-1][1]
    assert len(avisos) == 1 and avisos[0]["nombre"] == "Ana"


def test_ignora_updates_sin_texto():
    c, enviados, _ = hacer()
    r = c.post("/webhook/telegram", json={"update_id": 2, "edited_message": {}}, headers=H)
    assert r.status_code == 200 and enviados == []


def test_limitador_corta_el_spam():
    c, enviados, _ = hacer(limitador=Limitador(maximo=1))
    c.post("/webhook/telegram", json=upd("1"), headers=H)
    antes = len(enviados)
    c.post("/webhook/telegram", json=upd("1"), headers=H)
    assert len(enviados) == antes
