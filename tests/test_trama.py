import pytest

from observabilidad.trama import (
    ESTADOS, codificar, decodificar, discretizar_latencia)


def test_ejemplo_del_diseno():
    bits = codificar("operativo", 1, discretizar_latencia(230), 5)
    assert bits == "0000010001000101"
    assert int(bits, 2) == 0x0445


def test_ida_y_vuelta_de_todos_los_campos():
    for estado in ESTADOS:
        for servicio in range(16):
            for valor in range(64):
                for secuencia in range(16):
                    bits = codificar(estado, servicio, valor, secuencia)
                    assert decodificar(bits) == {
                        "estado": estado, "servicio_id": servicio,
                        "valor": valor, "secuencia": secuencia}


def test_latencia_tiene_tope_en_63():
    assert discretizar_latencia(499.9) == 9
    assert discretizar_latencia(500) == 10
    assert discretizar_latencia(5000) == 63


def test_estado_reservado_y_entradas_invalidas():
    assert decodificar("11" + "0" * 14)["estado"] == "reservado"
    with pytest.raises(ValueError):
        codificar("operativo", 16, 0, 0)
    with pytest.raises(ValueError):
        decodificar("0101")
