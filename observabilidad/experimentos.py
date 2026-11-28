"""Escenarios controlados y experimento BER: python -m observabilidad.experimentos"""
import csv
import random

from observabilidad import canal
from observabilidad.configuracion import RUTA_CONFIG, cargar
from observabilidad.receptor import MODOS, codificar, recibir
from observabilidad.simulador import generar
from observabilidad.trazas import alterar

METRICAS = (
    "enviadas", "corruptas", "detectadas", "no_detectadas", "descartadas",
    "recuperadas_exactas", "entregadas_correctas", "errores_residuales",
    "campos_invalidos", "bits_enviados")


def transmitir(modo, trama, posiciones):
    """Envía una trama, altera las posiciones y la compara con la original."""
    enviada = codificar(modo, trama)
    recibida = alterar(enviada, *posiciones)
    r = recibir(modo, recibida)
    corrupta = recibida != enviada
    entregada = r["datos"] is not None
    correcta = r["datos"] == trama
    conteo = {
        "enviadas": 1,
        "corruptas": int(corrupta),
        "detectadas": int(corrupta and r["detectado"]),
        "no_detectadas": int(corrupta and not r["detectado"]),
        "descartadas": int(not entregada),
        "recuperadas_exactas": int(corrupta and correcta),
        "entregadas_correctas": int(correcta),
        "errores_residuales": int(entregada and not correcta),
        "campos_invalidos": int(r["campos_validos"] is False),
        "bits_enviados": len(enviada),
    }
    return conteo, r["decision"]


def _sumar(total, conteo):
    for clave in METRICAS:
        total[clave] += conteo[clave]


def escenarios_controlados(registros):
    filas = []
    for modo in MODOS:
        for nombre, posiciones in canal.escenarios(modo).items():
            total = dict.fromkeys(METRICAS, 0)
            for r in registros:
                _sumar(total, transmitir(modo, r["trama"], posiciones)[0])
            filas.append({"modo": modo, "escenario": nombre,
                          "posiciones": " ".join(map(str, posiciones)), **total})
    return filas


def experimento_ber(config, registros):
    """Devuelve (resumen por BER y modo, detalle de cada transmisión)."""
    tramas = registros[:config["experimento"]["tramas"]]
    resumen, detalle = [], []
    for indice, ber in enumerate(config["experimento"]["ber"]):
        semilla = config["semilla_canal"] + indice
        rng = random.Random(semilla)
        totales = {m: dict.fromkeys(METRICAS, 0) for m in MODOS}
        for r in tramas:
            sorteos = canal.sortear(rng)  # el mismo ruido para los cinco modos
            for modo in MODOS:
                palabra = codificar(modo, r["trama"])
                posiciones = canal.aplicar_ber(palabra, sorteos, ber)[1]
                conteo, decision = transmitir(modo, r["trama"], posiciones)
                _sumar(totales[modo], conteo)
                detalle.append({
                    "ber": ber, "semilla": semilla, "id": r["id"], "modo": modo,
                    "posiciones": " ".join(map(str, posiciones)),
                    "decision": decision,
                    "error_residual": conteo["errores_residuales"]})
        resumen += [{"ber": ber, "semilla": semilla, "modo": m, **totales[m]}
                    for m in MODOS]
    return resumen, detalle


def _pct(parte, total):
    return round(100 * parte / total, 2) if total else ""


def matriz(resumen):
    """Compara los modos sumando todas las BER mayores que cero."""
    filas = []
    for modo in MODOS:
        seleccion = [f for f in resumen if f["modo"] == modo and f["ber"] > 0]
        t = {c: sum(f[c] for f in seleccion) for c in METRICAS}
        n = len(codificar(modo, "0" * 16))
        filas.append({
            "modo": modo, "n": n, "bits_redundantes": n - 16,
            "tasa_R": round(16 / n, 4), "sobrecarga_pct": 100 * (n - 16) / 16,
            "corruptas": t["corruptas"],
            "deteccion_pct": _pct(t["detectadas"], t["corruptas"]),
            "recuperacion_exacta_pct": _pct(
                t["recuperadas_exactas"], t["corruptas"]),
            "entrega_correcta_pct": _pct(
                t["entregadas_correctas"], t["enviadas"]),
            "descartadas": t["descartadas"],
            "errores_residuales": t["errores_residuales"],
        })
    return filas


def verificar(filas):
    """Controles para que los conteos no se contradigan."""
    for f in filas:
        assert (f["entregadas_correctas"] + f["errores_residuales"]
                + f["descartadas"]) == f["enviadas"]
        assert f["detectadas"] + f["no_detectadas"] == f["corruptas"]
        if f.get("ber") == 0:
            assert f["corruptas"] == 0


def guardar(filas, ruta):
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)


def main():
    config = cargar()
    carpeta = RUTA_CONFIG.parent / "resultados" / "tablas"
    carpeta.mkdir(parents=True, exist_ok=True)
    registros = generar(config)

    controlados = escenarios_controlados(registros)
    resumen, detalle = experimento_ber(config, registros)
    verificar(controlados + resumen)
    comparativa = matriz(resumen)

    guardar(controlados, carpeta / "escenarios.csv")
    guardar(resumen, carpeta / "ber.csv")
    guardar(detalle, carpeta / "ber_detalle.csv")
    guardar(comparativa, carpeta / "matriz.csv")

    print("Control de conteos: correcto")
    print(f"Transmisiones BER: {len(detalle)}")
    columnas = ("modo", "n", "corruptas", "deteccion_pct",
                "recuperacion_exacta_pct", "entrega_correcta_pct",
                "descartadas", "errores_residuales")
    titulos = ("modo", "n", "corrup", "detec%", "recup%", "correc%",
               "descart", "resid")
    print("".join(f"{t:>9}" for t in titulos))
    for fila in comparativa:
        print("".join(f"{fila[c]!s:>9}" for c in columnas))


if __name__ == "__main__":
    main()
