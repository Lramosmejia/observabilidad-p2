"""Genera los datos sintéticos de los tres servicios."""
import csv
import random

from observabilidad.trama import ESTADOS, codificar, discretizar_latencia

ALERTAS = ("verde", "amarillo", "rojo")

DICCIONARIO = {
    "id": "Número único del registro",
    "muestra": "Número de muestreo del servicio, desde 0",
    "servicio_id": "Identificador del servicio (4 bits)",
    "servicio": "Nombre ficticio del servicio",
    "secuencia": "Muestra módulo 16",
    "latencia_ms": "Latencia real simulada, en milisegundos",
    "error_pct": "Porcentaje real simulado de errores",
    "latencia_obs_ms": "Latencia vista por el monitor, con ruido",
    "error_obs_pct": "Porcentaje de errores visto por el monitor, con ruido",
    "x": "Estado real: operativo, degradado o no_disponible",
    "y": "Alerta del monitor: verde, amarillo o rojo",
    "valor_latencia": "Latencia real discretizada (0 a 63)",
    "trama": "Trama de 16 bits",
}


def clasificar(latencia_ms, error_pct, umbrales):
    """Devuelve 0, 1 o 2 según la gravedad."""
    for nivel, nombre in ((2, "no_disponible"), (1, "degradado")):
        limite = umbrales[nombre]
        if latencia_ms >= limite["latencia_ms"] or error_pct >= limite["errores_pct"]:
            return nivel
    return 0


def uniforme(rng, rango):
    # Solo usamos random(): Python garantiza repetir su secuencia con la semilla.
    minimo, maximo = rango
    return minimo + (maximo - minimo) * rng.random()


def elegir_condicion(rng, condiciones):
    sorteo = rng.random()
    acumulada = 0.0
    for condicion in condiciones:
        acumulada += condicion["probabilidad"]
        if sorteo < acumulada:
            return condicion
    return condiciones[-1]


def generar(config):
    """Crea la lista de registros repartiendo los servicios por turnos."""
    rng = random.Random(config["semilla_datos"])
    servicios = config["servicios"]
    ruido = config["ruido_monitor"]
    registros = []
    for i in range(config["registros"]):
        servicio = servicios[i % len(servicios)]
        muestra = i // len(servicios)
        condicion = elegir_condicion(rng, config["condiciones"])
        latencia = round(uniforme(rng, condicion["latencia_ms"]), 1)
        errores = round(uniforme(rng, condicion["errores_pct"]), 1)
        latencia_obs = round(latencia * uniforme(rng, ruido["factor_latencia"]), 1)
        ajuste = uniforme(rng, ruido["ajuste_errores_pct"])
        errores_obs = round(min(100.0, max(0.0, errores + ajuste)), 1)
        estado = ESTADOS[clasificar(latencia, errores, config["umbrales"])]
        alerta = ALERTAS[clasificar(latencia_obs, errores_obs, config["umbrales"])]
        valor = discretizar_latencia(latencia, config["intervalo_latencia_ms"])
        secuencia = muestra % 16
        registros.append({
            "id": i + 1, "muestra": muestra,
            "servicio_id": servicio["id"], "servicio": servicio["nombre"],
            "secuencia": secuencia,
            "latencia_ms": latencia, "error_pct": errores,
            "latencia_obs_ms": latencia_obs, "error_obs_pct": errores_obs,
            "x": estado, "y": alerta, "valor_latencia": valor,
            "trama": codificar(estado, servicio["id"], valor, secuencia),
        })
    return registros


def controlar(registros):
    """Cuenta filas, faltantes, duplicados, categorías y alertas erradas."""
    ids = [r["id"] for r in registros]
    gravedad = [(ESTADOS.index(r["x"]), ALERTAS.index(r["y"])) for r in registros]
    return {
        "filas": len(registros),
        "valores_faltantes": sum(
            r.get(campo) in (None, "") for r in registros for campo in DICCIONARIO),
        "ids_duplicados": len(ids) - len(set(ids)),
        "conteo_x": {e: sum(r["x"] == e for r in registros) for e in ESTADOS},
        "conteo_y": {a: sum(r["y"] == a for r in registros) for a in ALERTAS},
        "falsos_positivos": sum(y > x for x, y in gravedad),
        "falsos_negativos": sum(y < x for x, y in gravedad),
    }


def guardar_datos(registros, ruta):
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(DICCIONARIO))
        escritor.writeheader()
        escritor.writerows(registros)


def guardar_diccionario(ruta):
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["campo", "descripcion"])
        escritor.writerows(DICCIONARIO.items())
