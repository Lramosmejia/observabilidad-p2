"""Protege las tramas (M0 a M4) y aplica la política del receptor."""
from observabilidad import canal, crc, hamming, paridad
from observabilidad.trama import decodificar
from observabilidad.trazas import alterar

MODOS = ("M0", "M1", "M2", "M3", "M4")


def codificar(modo, trama):
    if modo == "M0":
        return trama
    if modo == "M1":
        return paridad.codificar(trama)
    if modo == "M2":
        return crc.codificar(trama)
    if modo == "M3":
        return hamming.codificar(trama)
    if modo == "M4":
        return hamming.codificar(crc.codificar(trama))
    raise ValueError(f"Modo desconocido: {modo}")


def recibir(modo, palabra, servicios_validos=(1, 2, 3)):
    """Decide: aceptada, corregida o descartada (con alerta de corrupción)."""
    posiciones = []
    falla = False
    if modo == "M0":
        datos = palabra
    elif modo == "M1":
        datos, fallas = paridad.decodificar(palabra)
        falla = bool(fallas)
    elif modo == "M2":
        datos, resto = crc.comprobar(palabra)
        falla = "1" in resto
    elif modo == "M3":
        datos, posiciones = hamming.decodificar(palabra)
    elif modo == "M4":
        # Primero corrige Hamming y después verifica el CRC.
        intermedio, posiciones = hamming.decodificar(palabra)
        datos, resto = crc.comprobar(intermedio)
        falla = "1" in resto
    else:
        raise ValueError(f"Modo desconocido: {modo}")

    corrigio = any(posiciones)
    if falla:
        decision, datos = "descartada", None
    else:
        decision = "corregida" if corrigio else "aceptada"

    # Control aparte: no cuenta como detección del mecanismo.
    campos_validos = None
    if datos is not None:
        campos = decodificar(datos)
        campos_validos = (campos["estado"] != "reservado"
                          and campos["servicio_id"] in servicios_validos)
    return {
        "decision": decision, "datos": datos,
        "detectado": falla or corrigio,
        "alerta_corrupcion": falla,
        "posiciones_corregidas": posiciones,
        "campos_validos": campos_validos,
    }


def main():
    trama = "0100100010100000"
    print(f"Trama original: {trama}")
    print(f"{'modo':5}{'escenario':24}{'alteradas':18}{'decision':12}resultado")
    for modo in MODOS:
        for nombre, posiciones in canal.escenarios(modo).items():
            recibida = alterar(codificar(modo, trama), *posiciones)
            r = recibir(modo, recibida)
            if r["datos"] is None:
                resultado = "alerta de corrupcion"
            elif r["datos"] == trama:
                resultado = "datos correctos"
            else:
                resultado = "DATOS ERRONEOS"
            print(f"{modo:5}{nombre:24}{str(posiciones):18}"
                  f"{r['decision']:12}{resultado}")


if __name__ == "__main__":
    main()
