from core.almacen import Almacen
from core.limitador import Limitador


def test_estado_ida_y_vuelta():
    a = Almacen()
    assert a.cargar("telegram", "1") is None
    a.guardar("telegram", "1", {"paso": "menu"})
    a.guardar("telegram", "1", {"paso": "nombre"})
    assert a.cargar("telegram", "1") == {"paso": "nombre"}
    assert a.cargar("telegram", "2") is None


def test_derivaciones():
    a = Almacen()
    a.registrar_derivacion("telegram", "1", {"intencion": "ventas", "nombre": "Ana", "detalle": "x"})
    assert a.listar_derivaciones() == [("telegram", "1", "ventas", "Ana", "x")]


def test_limitador_ventana():
    t = [0.0]
    lim = Limitador(maximo=2, ventana=60, reloj=lambda: t[0])
    assert lim.permitir("u") and lim.permitir("u") and not lim.permitir("u")
    assert lim.permitir("otro")
    t[0] = 61
    assert lim.permitir("u")
