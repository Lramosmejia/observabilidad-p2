import random

from observabilidad import canal
from observabilidad.receptor import MODOS, codificar, recibir
from observabilidad.trazas import alterar

TRAMA = "0100100010100000"
BITS = {"M0": 16, "M1": 18, "M2": 24, "M3": 28, "M4": 42}


def enviar(modo, posiciones):
    return recibir(modo, alterar(codificar(modo, TRAMA), *posiciones))


def test_longitudes_y_entrega_sin_error():
    for modo in MODOS:
        assert len(codificar(modo, TRAMA)) == BITS[modo]
        r = enviar(modo, [])
        assert (r["decision"], r["datos"], r["detectado"]) == (
            "aceptada", TRAMA, False)


def test_cada_bit_de_datos_esta_en_su_posicion_fisica():
    for modo in MODOS:
        palabra = codificar(modo, TRAMA)
        for d in range(1, 17):
            assert palabra[canal.posicion_fisica(modo, d) - 1] == TRAMA[d - 1]


def test_politica_ante_cualquier_error_simple():
    for modo in MODOS:
        for p in range(1, BITS[modo] + 1):
            r = enviar(modo, [p])
            if modo == "M0":
                assert r["datos"] != TRAMA and not r["detectado"]
            elif modo in ("M1", "M2"):
                assert r["decision"] == "descartada" and r["alerta_corrupcion"]
            else:
                assert (r["decision"], r["datos"]) == ("corregida", TRAMA)


def test_dos_errores_en_el_mismo_bloque():
    resultados = {
        m: enviar(m, canal.escenarios(m)["dos_bits_mismo_bloque"]) for m in MODOS}
    for modo in ("M0", "M1", "M3"):
        assert resultados[modo]["datos"] not in (None, TRAMA)
    for modo in ("M2", "M4"):
        assert resultados[modo]["decision"] == "descartada"


def test_campos_invalidos_se_informan_aparte():
    r = enviar("M0", [1, 2])  # el estado 01 pasa a 10, que es valido
    assert r["campos_validos"] is True
    r = enviar("M0", [1])  # el estado 01 pasa a 11, reservado
    assert r["campos_validos"] is False
    assert r["detectado"] is False


def test_ruido_aleatorio_reproducible_y_extremos():
    uno = canal.sortear(random.Random(7))
    assert uno == canal.sortear(random.Random(7))
    palabra = codificar("M4", TRAMA)
    assert canal.aplicar_ber(palabra, uno, 0) == (palabra, [])
    assert canal.aplicar_ber(palabra, uno, 1)[1] == list(range(1, 43))
    # Un modo corto recibe el mismo ruido que el largo en sus posiciones.
    corta = canal.aplicar_ber(codificar("M0", TRAMA), uno, 0.3)[1]
    larga = canal.aplicar_ber(palabra, uno, 0.3)[1]
    assert corta == [p for p in larga if p <= 16]
