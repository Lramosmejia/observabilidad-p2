"""Medidas de información en bits (logaritmos en base 2)."""
import math

TOLERANCIA = 1e-9


def informacion(p):
    """Información individual i(x). Si p = 0 no se evalúa y devuelve None."""
    if not 0 <= p <= 1:
        raise ValueError("Una probabilidad debe estar entre 0 y 1")
    if p == 0:
        return None
    return math.log2(1 / p)


def entropia(probabilidades):
    """H = suma de p * i(p). Los eventos con p = 0 no aportan."""
    if not math.isclose(sum(probabilidades), 1.0, abs_tol=TOLERANCIA):
        raise ValueError("Las probabilidades deben sumar 1")
    return sum((p * informacion(p) for p in probabilidades if p > 0), 0.0)


def contar(registros, estados, alertas):
    """Tabla conjunta n(x, y), incluidas las combinaciones con cero casos."""
    conteos = {(x, y): 0 for x in estados for y in alertas}
    for r in registros:
        conteos[(r["x"], r["y"])] += 1
    return conteos


def _condicionada(conteos, filas, columnas, total):
    """Entropía de las filas conocida la columna, con el detalle por columna."""
    detalle = {}
    for c in columnas:
        n_c = sum(conteos[(f, c)] for f in filas)
        if n_c == 0:
            detalle[c] = {"n": 0, "p": 0.0, "distribucion": None,
                          "h": None, "termino": 0.0}
            continue
        distribucion = {f: conteos[(f, c)] / n_c for f in filas}
        h = entropia(list(distribucion.values()))
        detalle[c] = {"n": n_c, "p": n_c / total, "distribucion": distribucion,
                      "h": h, "termino": n_c / total * h}
    return sum(d["termino"] for d in detalle.values()), detalle


def medidas(conteos, estados, alertas):
    """Calcula las entropías, la información mutua y sus comprobaciones."""
    total = sum(conteos.values())
    px = {x: sum(conteos[(x, y)] for y in alertas) / total for x in estados}
    py = {y: sum(conteos[(x, y)] for x in estados) / total for y in alertas}
    pxy = {clave: n / total for clave, n in conteos.items()}

    hx = entropia(list(px.values()))
    hy = entropia(list(py.values()))
    hxy = entropia(list(pxy.values()))
    hx_dado_y, detalle_y = _condicionada(conteos, estados, alertas, total)
    invertidos = {(y, x): n for (x, y), n in conteos.items()}
    hy_dado_x, _ = _condicionada(invertidos, alertas, estados, total)

    rutas = {
        "H(X) - H(X|Y)": hx - hx_dado_y,
        "H(X) + H(Y) - H(X,Y)": hx + hy - hxy,
        "H(Y) - H(Y|X)": hy - hy_dado_x,
    }
    i = rutas["H(X) - H(X|Y)"]

    def igual(a, b):
        return math.isclose(a, b, abs_tol=TOLERANCIA)

    controles = {
        "regla_cadena_HY": igual(hxy, hy + hx_dado_y),
        "regla_cadena_HX": igual(hxy, hx + hy_dado_x),
        "tres_rutas_iguales": all(igual(v, i) for v in rutas.values()),
        "I_dentro_de_limites": -TOLERANCIA <= i <= min(hx, hy) + TOLERANCIA,
        "HX_dado_Y_no_supera_HX": hx_dado_y <= hx + TOLERANCIA,
        "HX_dentro_de_limites": 0 <= hx <= math.log2(len(estados)) + TOLERANCIA,
        "HY_dentro_de_limites": 0 <= hy <= math.log2(len(alertas)) + TOLERANCIA,
    }
    return {
        "total": total, "px": px, "py": py, "pxy": pxy,
        "H(X)": hx, "H(Y)": hy, "H(X,Y)": hxy,
        "H(X|Y)": hx_dado_y, "H(Y|X)": hy_dado_x,
        "H(X)/log2|X|": hx / math.log2(len(estados)),
        "I(X;Y)": i, "rutas_I": rutas, "detalle_y": detalle_y,
        "controles": controles,
    }
