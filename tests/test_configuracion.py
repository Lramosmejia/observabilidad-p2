import pytest

from observabilidad.configuracion import cargar, validar


def test_configuracion_del_proyecto_es_valida():
    config = cargar()
    assert len(config["servicios"]) == 3
    assert config["registros"] >= 200


def test_rechaza_probabilidades_que_no_suman_uno():
    config = cargar()
    config["condiciones"][0]["probabilidad"] = 0.5
    with pytest.raises(ValueError):
        validar(config)


def test_rechaza_menos_de_200_registros():
    config = cargar()
    config["registros"] = 199
    with pytest.raises(ValueError):
        validar(config)
