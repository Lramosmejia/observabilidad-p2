from observabilidad.configuracion import cargar
from observabilidad.experimentos import (
    escenarios_controlados, experimento_ber, matriz, verificar)
from observabilidad.simulador import generar


def preparar(tramas=50):
    config = cargar()
    config["experimento"]["tramas"] = tramas
    return config, generar(config)


def test_conteos_de_escenarios_no_se_contradicen():
    filas = escenarios_controlados(preparar()[1][:50])
    assert len(filas) == 35
    verificar(filas)
    por_caso = {(f["modo"], f["escenario"]): f for f in filas}
    assert por_caso["M3", "un_bit"]["recuperadas_exactas"] == 50
    assert por_caso["M1", "dos_bits_mismo_bloque"]["no_detectadas"] == 50
    assert por_caso["M4", "dos_bits_mismo_bloque"]["descartadas"] == 50


def test_ber_cero_y_bits_enviados():
    resumen, detalle = experimento_ber(*preparar())
    verificar(resumen)
    assert len(resumen) == 25
    assert len(detalle) == 50 * 25
    for f in resumen:
        assert f["bits_enviados"] % 50 == 0
        if f["ber"] == 0:
            assert f["entregadas_correctas"] == 50


def test_experimento_reproducible():
    assert experimento_ber(*preparar()) == experimento_ber(*preparar())


def test_matriz_con_tasas_de_la_guia():
    filas = matriz(experimento_ber(*preparar())[0])
    assert [f["n"] for f in filas] == [16, 18, 24, 28, 42]
    assert [round(f["tasa_R"], 3) for f in filas] == [
        1.0, 0.889, 0.667, 0.571, 0.381]
