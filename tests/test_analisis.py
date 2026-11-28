from observabilidad.analisis import (
    elegir, escenarios_sensibilidad, recorrido)
from observabilidad.configuracion import cargar, validar
from observabilidad.simulador import generar


def test_cambia_una_cosa_a_la_vez_sin_alterar_el_caso_base():
    config = cargar()
    variantes = escenarios_sensibilidad(config)
    assert config == cargar()
    for variante in variantes.values():
        validar(variante)
    assert variantes["otras_ber"]["condiciones"] == config["condiciones"]
    assert variantes["mas_incidentes"]["experimento"] == config["experimento"]


def test_la_eleccion_depende_de_la_prioridad():
    filas = [
        {"modo": "A", "residual_pct": 1, "entrega_correcta_pct": 95,
         "bits_por_trama": 28},
        {"modo": "B", "residual_pct": 0, "entrega_correcta_pct": 90,
         "bits_por_trama": 42}]
    assert elegir(filas, "integridad") == "B"
    assert elegir(filas, "entrega") == "A"


def test_recorrido_cubre_los_cinco_modos():
    texto = "\n".join(recorrido(generar(cargar())[22]))
    for modo in ("M0", "M1", "M2", "M3", "M4"):
        assert f"{modo} dos_bits_mismo_bloque" in texto
    assert "ALERTA DE CORRUPCION" in texto
