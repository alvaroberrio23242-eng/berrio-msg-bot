import time
from collections import defaultdict, deque


class Limitador:
    """Ventana deslizante por clave (por usuario): protege el costo de la IA y evita spam."""

    def __init__(self, maximo=10, ventana=60, reloj=time.monotonic):
        self._max, self._ventana, self._reloj = maximo, ventana, reloj
        self._h = defaultdict(deque)

    def permitir(self, clave):
        ahora, q = self._reloj(), self._h[clave]
        while q and ahora - q[0] >= self._ventana:
            q.popleft()
        if len(q) >= self._max:
            return False
        q.append(ahora)
        return True
