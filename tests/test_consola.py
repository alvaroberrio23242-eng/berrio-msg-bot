from run_consola import chatear


def test_conversacion_completa_por_consola():
    entradas = iter(["hola", "1", "Ana", "Quiero cotizar", "salir"])
    salidas = []
    chatear(leer=lambda p: next(entradas), escribir=salidas.append)
    assert any("No te entendí" in s for s in salidas)
    assert any("Gracias, Ana" in s for s in salidas)
    assert any("derivacion registrada" in s for s in salidas)


def test_sale_con_fin_de_entrada():
    def leer(p):
        raise EOFError

    salidas = []
    chatear(leer=leer, escribir=salidas.append)
    assert len(salidas) == 1
