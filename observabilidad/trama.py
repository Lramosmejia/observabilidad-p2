"""Trama de 16 bits: estado (2), servicio (4), latencia (6), secuencia (4)."""

ESTADOS = ("operativo", "degradado", "no_disponible")


def discretizar_latencia(latencia_ms, intervalo_ms=50):
    """Convierte milisegundos en un número de 0 a 63."""
    if latencia_ms < 0:
        raise ValueError("La latencia no puede ser negativa")
    return min(63, int(latencia_ms // intervalo_ms))


def codificar(estado, servicio_id, valor, secuencia):
    """Devuelve la trama como texto de 16 bits (el más significativo primero)."""
    if estado not in ESTADOS:
        raise ValueError(f"Estado desconocido: {estado}")
    campos = (("servicio", servicio_id, 15), ("valor", valor, 63),
              ("secuencia", secuencia, 15))
    for nombre, dato, maximo in campos:
        if not 0 <= dato <= maximo:
            raise ValueError(f"{nombre} debe estar entre 0 y {maximo}")
    return f"{ESTADOS.index(estado):02b}{servicio_id:04b}{valor:06b}{secuencia:04b}"


def decodificar(bits):
    """Separa los cuatro campos. El código 11 se informa como reservado."""
    if len(bits) != 16 or set(bits) - {"0", "1"}:
        raise ValueError("La trama debe tener exactamente 16 bits")
    codigo = int(bits[0:2], 2)
    return {
        "estado": ESTADOS[codigo] if codigo < len(ESTADOS) else "reservado",
        "servicio_id": int(bits[2:6], 2),
        "valor": int(bits[6:12], 2),
        "secuencia": int(bits[12:16], 2),
    }
