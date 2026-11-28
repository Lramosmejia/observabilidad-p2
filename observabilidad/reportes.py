"""Escribe las tablas de resultados."""
import csv
import json

from observabilidad.informacion import entropia, informacion

RESUMEN = ("H(X)", "H(Y)", "H(X,Y)", "H(X|Y)", "H(Y|X)",
           "I(X;Y)", "H(X)/log2|X|")


def _escribir_csv(ruta, encabezado, filas):
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(encabezado)
        escritor.writerows(filas)


def guardar_informacion(resultado, conteos, estados, alertas, carpeta):
    total = resultado["total"]

    individual = []
    for variable, marginal in (("X", resultado["px"]), ("Y", resultado["py"])):
        # De mayor a menor sorpresa; lo no observado queda al final.
        for categoria, p in sorted(marginal.items(),
                                   key=lambda par: (par[1] == 0, par[1])):
            i = informacion(p)
            individual.append([
                variable, categoria, round(p * total), p,
                "no observado" if i is None else i,
                0.0 if i is None else p * i])
    _escribir_csv(carpeta / "informacion_individual.csv",
                  ["variable", "categoria", "n", "p", "i_bits", "p_por_i"],
                  individual)

    conjunta = []
    for ix, x in enumerate(estados):
        for iy, y in enumerate(alertas):
            tipo = ("correcta" if iy == ix
                    else "falso positivo" if iy > ix else "falso negativo")
            detalle = resultado["detalle_y"][y]["distribucion"]
            conjunta.append([
                x, y, conteos[(x, y)], resultado["pxy"][(x, y)],
                "" if detalle is None else detalle[x], tipo])
    _escribir_csv(carpeta / "conjunta.csv",
                  ["x", "y", "n", "p_xy", "p_x_dado_y", "tipo_alerta"],
                  conjunta)

    _escribir_csv(
        carpeta / "condicional.csv",
        ["y", "n", "p_y", "H_X_dado_y", "termino"],
        [[y, d["n"], d["p"], "" if d["h"] is None else d["h"], d["termino"]]
         for y, d in resultado["detalle_y"].items()])

    resumen = {clave: resultado[clave] for clave in RESUMEN}
    resumen["rutas_I"] = resultado["rutas_I"]
    resumen["controles"] = resultado["controles"]
    # Distribuciones de prueba, separadas de la muestra principal.
    resumen["pruebas_extremos"] = {
        "cierta (1, 0, 0)": entropia([1.0, 0.0, 0.0]),
        "uniforme (1/3, 1/3, 1/3)": entropia([1 / 3] * 3),
    }
    texto = json.dumps(resumen, indent=2, ensure_ascii=False)
    (carpeta / "medidas.json").write_text(texto, encoding="utf-8")
    return resumen
