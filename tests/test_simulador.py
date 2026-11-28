from observabilidad.configuracion import cargar
from observabilidad.simulador import clasificar, controlar, generar
from observabilidad.trama import decodificar


def test_umbrales_en_los_limites():
    umbrales = cargar()["umbrales"]
    assert clasificar(499.9, 4.9, umbrales) == 0
    assert clasificar(500, 0, umbrales) == 1
    assert clasificar(0, 5, umbrales) == 1
    assert clasificar(2000, 0, umbrales) == 2
    assert clasificar(0, 50, umbrales) == 2


def test_cantidad_sin_faltantes_ni_duplicados():
    control = controlar(generar(cargar()))
    assert control["filas"] == 1000
    assert control["valores_faltantes"] == 0
    assert control["ids_duplicados"] == 0
    assert sum(control["conteo_x"].values()) == 1000
    assert control["falsos_positivos"] > 0
    assert control["falsos_negativos"] > 0


def test_misma_semilla_repite_y_otra_cambia():
    config = cargar()
    primera = generar(config)
    assert primera == generar(config)
    config["semilla_datos"] += 1
    assert primera != generar(config)


def test_cada_trama_coincide_con_su_registro():
    for r in generar(cargar()):
        assert decodificar(r["trama"]) == {
            "estado": r["x"], "servicio_id": r["servicio_id"],
            "valor": r["valor_latencia"], "secuencia": r["secuencia"]}
