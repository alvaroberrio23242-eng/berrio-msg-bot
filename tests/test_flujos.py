from core.flujos import MENU, estado_inicial, procesar

nada = lambda t: None


def test_numero_elige_ventas_y_pide_nombre():
    e, r, d = procesar(estado_inicial(), "1", nada)
    assert e["paso"] == "nombre" and e["intencion"] == "ventas"
    assert r == ["¿Cómo te llamas?"] and d is None


def test_texto_libre_usa_clasificador():
    e, _, _ = procesar(estado_inicial(), "quiero saber el precio", lambda t: "ventas")
    assert e["intencion"] == "ventas"


def test_no_entendido_vuelve_al_menu():
    e, r, d = procesar(estado_inicial(), "asdf", nada)
    assert e["paso"] == "menu" and r[0].startswith("No te entendí") and MENU in r[0] and d is None


def test_clasificador_con_etiqueta_invalida_se_ignora():
    e, r, _ = procesar(estado_inicial(), "hola", lambda t: "borrar_todo")
    assert e["paso"] == "menu" and "No te entendí" in r[0]


def test_flujo_completo_deriva():
    e, _, _ = procesar(estado_inicial(), "2", nada)
    e, r, d = procesar(e, "Ana", nada)
    assert e["paso"] == "detalle" and "problema" in r[0] and d is None
    e, r, d = procesar(e, "No carga la página", nada)
    assert e["paso"] == "fin"
    assert d == {"intencion": "soporte", "nombre": "Ana", "detalle": "No carga la página"}
    assert "Ana" in r[0]


def test_humano_deriva_directo():
    e, _, d = procesar(estado_inicial(), "4", nada)
    assert e["paso"] == "fin" and d["intencion"] == "humano"


def test_nombre_demasiado_largo_se_repite():
    e, _, _ = procesar(estado_inicial(), "1", nada)
    e2, r, d = procesar(e, "x" * 100, nada)
    assert e2["paso"] == "nombre" and d is None and "nombre" in r[0]


def test_reset_en_cualquier_paso():
    e, _, _ = procesar(estado_inicial(), "1", nada)
    e, r, _ = procesar(e, "/menu", nada)
    assert e == estado_inicial() and r == [MENU]


def test_despues_de_derivar_no_deriva_dos_veces():
    e, _, _ = procesar(estado_inicial(), "4", nada)
    e, r, d = procesar(e, "hola otra vez", nada)
    assert d is None and "/menu" in r[0]


def test_texto_vacio_no_responde():
    e = estado_inicial()
    assert procesar(e, "   ", nada) == (e, [], None)


def test_no_modifica_el_estado_original():
    e = estado_inicial()
    procesar(e, "1", nada)
    assert e == estado_inicial()


def test_texto_largo_se_recorta():
    e, _, _ = procesar({"paso": "detalle", "intencion": "ventas", "datos": {"nombre": "Ana"}}, "a" * 900, nada)
    assert e["paso"] == "fin"
