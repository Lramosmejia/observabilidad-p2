"""Trazas paso a paso: python -m observabilidad.trazas"""
from observabilidad import crc, hamming, paridad
from observabilidad.configuracion import RUTA_CONFIG, cargar
from observabilidad.simulador import generar
from observabilidad.trama import ESTADOS


def alterar(bits, *posiciones):
    """Invierte los bits de las posiciones dadas (la primera es 1)."""
    lista = list(bits)
    for p in posiciones:
        lista[p - 1] = str(1 - int(lista[p - 1]))
    return "".join(lista)


def traza_paridad(trama):
    palabra = paridad.codificar(trama)
    lineas = ["PARIDAD (M1)", f"trama      {trama}",
              f"enviada    {palabra} (18 bits)"]
    for nombre, posiciones in (("sin error", ()), ("1 bit", (1,)),
                               ("2 bits, mismo byte", (1, 2))):
        recibida = alterar(palabra, *posiciones)
        fallas = paridad.decodificar(recibida)[1]
        lineas.append(f"{nombre} {list(posiciones)}: {recibida} "
                      f"bytes con falla: {fallas}")
    return lineas


def traza_crc(trama):
    dividendo = trama + "0" * crc.GRADO
    resto, pasos = crc.dividir(dividendo)
    palabra = trama + resto
    lineas = ["CRC-8 (M2)", f"m(x)          {trama}",
              f"m(x)x^8       {dividendo}", f"g(x)          {crc.GENERADOR}", ""]
    for i, antes, despues in pasos:
        lineas += [f"posicion {i + 1:2d}   {antes}",
                   f"XOR           {' ' * i}{crc.GENERADOR}",
                   f"resultado     {despues}", ""]
    lineas += [f"resto r(x)    {resto}", f"enviada       {palabra} (24 bits)"]
    # El último caso suma el generador a la palabra: el CRC no lo puede ver.
    casos = (("sin error", ()), ("1 bit", (1,)), ("2 bits", (1, 2)),
             ("rafaga de 4", (1, 2, 3, 4)),
             ("patron del generador", (1, 7, 8, 9)))
    for nombre, posiciones in casos:
        recibida = alterar(palabra, *posiciones)
        resto_rx = crc.comprobar(recibida)[1]
        marca = "detecta" if "1" in resto_rx else "resto cero"
        lineas.append(f"{nombre} {list(posiciones)}: resto {resto_rx} -> {marca}")
    return lineas


def traza_hamming(trama):
    datos = trama[:4]
    palabra = hamming.codificar_bloque(datos)
    lineas = ["HAMMING (7,4)", f"datos D1..D4  {datos}"]
    for p, posiciones in hamming.CONTROLES.items():
        otros = " XOR ".join(palabra[q - 1] for q in posiciones[1:])
        lineas.append(f"P{p} = posiciones {posiciones[1:]}: {otros} = {palabra[p - 1]}")
    lineas += [f"palabra       {palabra}", "",
               "alterado recibida S1 S2 S4 S4S2S1 posicion corregida datos"]
    casos = [()] + [(p,) for p in range(1, 8)] + [(1, 2), (3, 5)]
    for posiciones in casos:
        recibida = alterar(palabra, *posiciones)
        s1, s2, s4, _ = hamming.sindrome(recibida)
        salida, corregida, posicion = hamming.decodificar_bloque(recibida)
        veredicto = "correcto" if salida == datos else "INCORRECTO"
        lineas.append(
            f"{str(list(posiciones)):8} {recibida}  {s1}  {s2}  {s4}  "
            f"{s4}{s2}{s1}    {posicion}        {corregida}   {salida} {veredicto}")
    m3 = hamming.codificar(trama)
    m4 = hamming.codificar(crc.codificar(trama))
    lineas += ["", f"M3 ({len(m3)} bits) {m3}", f"M4 ({len(m4)} bits) {m4}"]
    return lineas


def main():
    registros = generar(cargar())
    carpeta = RUTA_CONFIG.parent / "resultados" / "trazas"
    carpeta.mkdir(parents=True, exist_ok=True)

    ejemplos = [next(r for r in registros if r["x"] == e) for e in ESTADOS]
    lineas = ["TRES TRAMAS DE EJEMPLO"]
    for r in ejemplos:
        lineas.append(f"id {r['id']:4d} {r['x']:14} {r['servicio']:18} "
                      f"{r['trama']}  M1: {paridad.codificar(r['trama'])}")
    elegida = ejemplos[1]["trama"]

    archivos = {"ejemplos.txt": lineas, "paridad.txt": traza_paridad(elegida),
                "crc.txt": traza_crc(elegida),
                "hamming.txt": traza_hamming(elegida)}
    for nombre, contenido in archivos.items():
        (carpeta / nombre).write_text("\n".join(contenido) + "\n", encoding="utf-8")
        print(f"Creado: resultados/trazas/{nombre}")


if __name__ == "__main__":
    main()
