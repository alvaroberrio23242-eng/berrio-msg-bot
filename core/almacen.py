"""Estado de conversaciones y derivaciones en SQLite (suficiente para ~100 mensajes al dia)."""
import json
import sqlite3
import threading
import time


class Almacen:
    def __init__(self, ruta=":memory:"):
        self._c = sqlite3.connect(ruta, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock:
            self._c.executescript(
                """
                CREATE TABLE IF NOT EXISTS estados(
                    canal TEXT, usuario_id TEXT, estado TEXT NOT NULL, actualizado REAL NOT NULL,
                    PRIMARY KEY(canal, usuario_id));
                CREATE TABLE IF NOT EXISTS derivaciones(
                    id INTEGER PRIMARY KEY AUTOINCREMENT, canal TEXT, usuario_id TEXT,
                    intencion TEXT, nombre TEXT, detalle TEXT, creado REAL NOT NULL);
                """
            )

    def cargar(self, canal, usuario_id):
        with self._lock:
            fila = self._c.execute(
                "SELECT estado FROM estados WHERE canal=? AND usuario_id=?", (canal, usuario_id)
            ).fetchone()
        return json.loads(fila[0]) if fila else None

    def guardar(self, canal, usuario_id, estado):
        with self._lock:
            self._c.execute(
                "INSERT OR REPLACE INTO estados VALUES (?,?,?,?)",
                (canal, usuario_id, json.dumps(estado), time.time()),
            )
            self._c.commit()

    def registrar_derivacion(self, canal, usuario_id, d):
        with self._lock:
            self._c.execute(
                "INSERT INTO derivaciones(canal,usuario_id,intencion,nombre,detalle,creado) VALUES (?,?,?,?,?,?)",
                (canal, usuario_id, d["intencion"], d["nombre"], d["detalle"], time.time()),
            )
            self._c.commit()

    def listar_derivaciones(self):
        with self._lock:
            return self._c.execute(
                "SELECT canal,usuario_id,intencion,nombre,detalle FROM derivaciones ORDER BY id"
            ).fetchall()
