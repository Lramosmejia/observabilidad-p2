"""Hamming (7,4), paridad par, orden P1 P2 D1 P4 D2 D3 D4."""

CONTROLES = {1: (1, 3, 5, 7), 2: (2, 3, 6, 7), 4: (4, 5, 6, 7)}
POSICIONES_DATOS = (3, 5, 6, 7)


def _paridad(palabra, posiciones):
    return sum(int(palabra[p - 1]) for p in posiciones) % 2


def codificar_bloque(datos):
    if len(datos) != 4:
        raise ValueError("El bloque debe tener 4 bits")
    palabra = ["0"] * 7
    for posicion, bit in zip(POSICIONES_DATOS, datos):
        palabra[posicion - 1] = bit
    for p, posiciones in CONTROLES.items():
        palabra[p - 1] = str(_paridad(palabra, posiciones))
    return "".join(palabra)


def sindrome(palabra):
    """Devuelve (S1, S2, S4, posición señalada). Posición 0: sin error visible."""
    s1, s2, s4 = (_paridad(palabra, CONTROLES[p]) for p in (1, 2, 4))
    return s1, s2, s4, 4 * s4 + 2 * s2 + s1


def decodificar_bloque(palabra):
    """Corrige como máximo un bit. Devuelve (datos, corregida, posición)."""
    posicion = sindrome(palabra)[3]
    corregida = list(palabra)
    if posicion:
        corregida[posicion - 1] = str(1 - int(corregida[posicion - 1]))
    corregida = "".join(corregida)
    datos = "".join(corregida[p - 1] for p in POSICIONES_DATOS)
    return datos, corregida, posicion


def codificar(bits):
    if len(bits) % 4:
        raise ValueError("La longitud debe ser múltiplo de 4")
    return "".join(codificar_bloque(bits[i:i + 4]) for i in range(0, len(bits), 4))


def decodificar(bits):
    """Devuelve (datos, posición corregida en cada bloque)."""
    if len(bits) % 7:
        raise ValueError("La longitud debe ser múltiplo de 7")
    bloques = [decodificar_bloque(bits[i:i + 7]) for i in range(0, len(bits), 7)]
    return "".join(b[0] for b in bloques), [b[2] for b in bloques]
