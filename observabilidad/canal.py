"""Canal con ruido: escenarios controlados y errores aleatorios por BER."""
from observabilidad.trazas import alterar

MAXIMO_BITS = 42


def posicion_fisica(modo, d):
    """Posición transmitida (desde 1) del bit de datos d (1 a 16)."""
    if not 1 <= d <= 16:
        raise ValueError("El bit de datos debe estar entre 1 y 16")
    if modo == "M1":
        return d if d <= 8 else d + 1
    if modo in ("M3", "M4"):
        bloque, lugar = divmod(d - 1, 4)
        return 7 * bloque + (3, 5, 6, 7)[lugar]
    return d


def _rafaga(modo, d, largo):
    inicio = posicion_fisica(modo, d)
    return list(range(inicio, inicio + largo))


def escenarios(modo):
    """Posiciones alteradas en cada escenario controlado."""
    uno = posicion_fisica(modo, 1)
    return {
        "sin_error": [],
        "un_bit": [uno],
        "dos_bits_mismo_bloque": [uno, posicion_fisica(modo, 2)],
        "rafaga_3": _rafaga(modo, 1, 3),
        "rafaga_4": _rafaga(modo, 1, 4),
        "rafaga_5": _rafaga(modo, 1, 5),
        "rafaga_entre_bloques": _rafaga(modo, 8, 4),
    }


def sortear(rng):
    """Un número por posición posible; los cinco modos comparten estos sorteos."""
    return [rng.random() for _ in range(MAXIMO_BITS)]


def aplicar_ber(palabra, sorteos, ber):
    """Invierte la posición k si su sorteo es menor que la BER."""
    posiciones = [k for k, u in enumerate(sorteos[:len(palabra)], 1) if u < ber]
    return alterar(palabra, *posiciones), posiciones
