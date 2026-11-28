"""M2: CRC-8 con g(x) = x^8 + x^2 + x + 1, sin reflexión ni XOR final."""

GENERADOR = "100000111"
GRADO = len(GENERADOR) - 1


def dividir(bits):
    """División módulo 2. Devuelve (resto, pasos) para poder revisarla."""
    trabajo = list(bits)
    pasos = []
    for i in range(len(trabajo) - GRADO):
        if trabajo[i] == "1":
            antes = "".join(trabajo)
            for j, g in enumerate(GENERADOR):
                trabajo[i + j] = str(int(trabajo[i + j]) ^ int(g))
            pasos.append((i, antes, "".join(trabajo)))
    return "".join(trabajo[-GRADO:]), pasos


def calcular(mensaje):
    """Resto de m(x) * x^8 entre g(x)."""
    return dividir(mensaje + "0" * GRADO)[0]


def codificar(mensaje):
    return mensaje + calcular(mensaje)


def comprobar(palabra):
    """Devuelve (datos, resto). Un resto distinto de cero indica error."""
    return palabra[:-GRADO], dividir(palabra)[0]
