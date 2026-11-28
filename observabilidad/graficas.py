"""Figuras a partir de las tablas: python -m observabilidad.graficas"""
import csv
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from observabilidad.configuracion import RUTA_CONFIG  # noqa: E402

AZUL, NARANJA = "#257de0", "#f47230"
# Cada modo combina color, marcador y línea para distinguirse sin color.
ESTILOS = {
    "M0": ("#257de0", "o", "-"), "M1": ("#f47230", "s", "--"),
    "M2": ("#00b894", "^", "-."), "M3": ("#f2a600", "D", ":"),
    "M4": ("#ee7fac", "v", "-")}
FUENTE = "Datos sintéticos, semillas registradas en config.json"


def _leer(ruta):
    with open(ruta, newline="", encoding="utf-8-sig") as archivo:
        return list(csv.DictReader(archivo))


def _terminar(figura, ejes, ruta):
    for eje in ejes:
        eje.spines[["top", "right"]].set_visible(False)
        eje.grid(axis="y", alpha=0.25)
        eje.set_axisbelow(True)
    figura.text(0.01, 0.01, FUENTE, fontsize=8, color="#666666")
    figura.tight_layout(rect=(0, 0.04, 1, 1))
    figura.savefig(ruta, dpi=200)
    plt.close(figura)
    print(f"Creada: resultados/graficas/{ruta.name}")


def entropias(tablas, salida):
    medidas = json.loads((tablas / "medidas.json").read_text(encoding="utf-8"))
    nombres = ("H(X)", "H(Y)", "H(X|Y)", "I(X;Y)")
    figura, eje = plt.subplots(figsize=(7, 4.5))
    barras = eje.bar(nombres, [medidas[n] for n in nombres], color=AZUL, width=0.6)
    eje.bar_label(barras, fmt="%.3f", padding=2)
    eje.set_title("Entropía e información de estados (n = 1000)")
    eje.set_ylabel("bits")
    _terminar(figura, [eje], salida / "fig1_entropias.png")


def contribuciones(tablas, salida):
    filas = {f["categoria"]: f
             for f in _leer(tablas / "informacion_individual.csv")
             if f["variable"] == "X"}
    estados = ("operativo", "degradado", "no_disponible")
    figura, ejes = plt.subplots(1, 2, figsize=(10, 4.5))
    paneles = (("p", "Probabilidad p(x)", "probabilidad", AZUL),
               ("p_por_i", "Contribución p(x)·i(x) a H(X)", "bits", NARANJA))
    for eje, (campo, titulo, unidad, color) in zip(ejes, paneles):
        barras = eje.bar(estados, [float(filas[e][campo]) for e in estados],
                         color=color, width=0.6)
        eje.bar_label(barras, fmt="%.3f", padding=2)
        eje.set_title(titulo)
        eje.set_ylabel(unidad)
    _terminar(figura, ejes, salida / "fig2_contribuciones.png")


def curvas_ber(tablas, salida):
    filas = _leer(tablas / "ber.csv")
    figura, ejes = plt.subplots(1, 2, figsize=(11, 4.8))
    paneles = (("entregadas_correctas", "Entregadas exactamente"),
               ("errores_residuales", "Entregadas con error (residual)"))
    for eje, (campo, titulo) in zip(ejes, paneles):
        for modo, (color, marcador, linea) in ESTILOS.items():
            serie = [f for f in filas if f["modo"] == modo]
            valores = [100 * int(f[campo]) / int(f["enviadas"]) for f in serie]
            # Las curvas en cero se tapan entre sí: la leyenda lo aclara.
            nota = " (0 en la muestra)" if max(valores) == 0 else ""
            eje.plot([float(f["ber"]) for f in serie], valores,
                     label=modo + nota, color=color, marker=marcador,
                     linestyle=linea, linewidth=2, markersize=7)
        eje.set_title(titulo)
        eje.set_xlabel("BER (probabilidad de error por bit)")
        eje.set_ylabel("% de las tramas enviadas")
        eje.legend(title="Modo", frameon=False)
    figura.suptitle("Efecto de la BER (1000 tramas por modo y punto)")
    _terminar(figura, ejes, salida / "fig3_ber.png")


def costo(tablas, salida):
    filas = _leer(tablas / "matriz.csv")
    modos = [f["modo"] for f in filas]
    redundancia = [int(f["bits_redundantes"]) for f in filas]
    figura, eje = plt.subplots(figsize=(7, 4.8))
    eje.bar(modos, [16] * 5, color=AZUL, width=0.6, label="Datos")
    barras = eje.bar(modos, redundancia, bottom=16, color=NARANJA, width=0.6,
                     label="Redundancia", edgecolor="white", linewidth=1)
    eje.bar_label(barras, labels=[
        f"n={f['n']}\nR={float(f['tasa_R']):.3f}" for f in filas], padding=3)
    eje.set_ylim(0, 52)
    eje.set_title("Costo en bits por trama")
    eje.set_ylabel("bits")
    eje.legend(frameon=False, loc="upper left")
    _terminar(figura, [eje], salida / "fig4_costo.png")


def main():
    resultados = RUTA_CONFIG.parent / "resultados"
    tablas, salida = resultados / "tablas", resultados / "graficas"
    salida.mkdir(parents=True, exist_ok=True)
    for figura in (entropias, contribuciones, curvas_ber, costo):
        figura(tablas, salida)


if __name__ == "__main__":
    main()
