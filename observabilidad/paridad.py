"""M1: un bit de paridad par después de cada byte (16 -> 18 bits)."""


def bit_paridad(bits):
    """Bit que deja una cantidad par de unos."""
    return str(bits.count("1") % 2)


def codificar(trama):
    if len(trama) != 16:
        raise ValueError("La trama debe tener 16 bits")
    alto, bajo = trama[:8], trama[8:]
    return alto + bit_paridad(alto) + bajo + bit_paridad(bajo)


def decodificar(palabra):
    """Devuelve (datos, bytes que fallan). No corrige."""
    if len(palabra) != 18:
        raise ValueError("La palabra debe tener 18 bits")
    bloques = (palabra[:9], palabra[9:])
    fallas = [n for n, b in enumerate(bloques, 1) if b.count("1") % 2]
    return bloques[0][:8] + bloques[1][:8], fallas
