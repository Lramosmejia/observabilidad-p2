import math

import pytest

from observabilidad.configuracion import cargar
from observabilidad.informacion import contar, entropia, informacion, medidas
from observabilidad.simulador import ALERTAS, generar
from observabilidad.trama import ESTADOS


def test_propiedades_de_la_informacion():
    assert informacion(1) == 0
    assert informacion(0.5) == 1
    assert informacion(0) is None
    assert informacion(0.1) > informacion(0.9) >= 0
    # Eventos independientes: las informaciones se suman.
    assert informacion(0.5 * 0.25) == pytest.approx(
        informacion(0.5) + informacion(0.25))


def test_extremos_de_la_entropia():
    assert entropia([1, 0, 0]) == 0
    assert entropia([1 / 3] * 3) == pytest.approx(math.log2(3))
    with pytest.raises(ValueError):
        entropia([0.5, 0.4])


def test_independencia_no_aporta_informacion():
    conteos = {("a", "c"): 25, ("a", "d"): 25, ("b", "c"): 25, ("b", "d"): 25}
    assert medidas(conteos, "ab", "cd")["I(X;Y)"] == pytest.approx(0)


def test_alerta_perfecta_elimina_la_incertidumbre():
    conteos = {("a", "c"): 50, ("a", "d"): 0, ("b", "c"): 0, ("b", "d"): 50}
    r = medidas(conteos, "ab", "cd")
    assert r["H(X|Y)"] == pytest.approx(0)
    assert r["I(X;Y)"] == pytest.approx(r["H(X)"])


def test_alerta_nunca_emitida():
    conteos = {("a", "c"): 6, ("a", "d"): 0, ("b", "c"): 4, ("b", "d"): 0}
    r = medidas(conteos, "ab", "cd")
    assert r["detalle_y"]["d"]["h"] is None
    assert all(r["controles"].values())


def test_controles_en_los_datos_del_proyecto():
    conteos = contar(generar(cargar()), ESTADOS, ALERTAS)
    r = medidas(conteos, ESTADOS, ALERTAS)
    assert sum(conteos.values()) == 1000
    assert sum(r["px"].values()) == pytest.approx(1)
    assert all(r["controles"].values())
