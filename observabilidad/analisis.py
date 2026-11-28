"""Sensibilidad, criterios de decisión y recorrido completo.

Uso: python -m observabilidad.analisis
"""
import copy

from observabilidad import canal
from observabilidad.configuracion import RUTA_CONFIG, cargar
from observabilidad.experimentos import experimento_ber, guardar, verificar
from observabilidad.informacion import contar, medidas
from observabilidad.receptor import MODOS, codificar, recibir
from observabilidad.simulador import ALERTAS, controlar, generar
from observabilidad.trama import ESTADOS, decodificar
from observabilidad.trazas import alterar

BER_NUEVAS = [0.002, 0.005, 0.02, 0.1]
PROBABILIDADES_NUEVAS = [0.50, 0.30, 0.20]  # más incidentes


def escenarios_sensibilidad(config):
    """Un cambio a la vez respecto del caso base."""
    otra_ber = copy.deepcopy(config)
    otra_ber["experimento"]["ber"] = BER_NUEVAS
    otra_ber["semilla_canal"] += 100
    otra_distribucion = copy.deepcopy(config)
    for condicion, p in zip(otra_distribucion["condiciones"],
                            PROBABILIDADES_NUEVAS):
        condicion["probabilidad"] = p
    return {"base": config, "otras_ber": otra_ber,
            "mas_incidentes": otra_distribucion}


def criterios(escenario, resumen):
    """Tres criterios: integridad, entrega sin retransmisión y tráfico."""
    filas = []
    for f in resumen:
        n = f["enviadas"]
        filas.append({
            "escenario": escenario, "ber": f["ber"], "modo": f["modo"],
            "residual_pct": round(100 * f["errores_residuales"] / n, 2),
            "entrega_correcta_pct": round(
                100 * f["entregadas_correctas"] / n, 2),
            "descartadas_pct": round(100 * f["descartadas"] / n, 2),
            "bits_por_trama": f["bits_enviados"] // n})
    return filas


def elegir(filas, prioridad):
    """Mejor modo según la prioridad; los empates usan el siguiente criterio."""
    if prioridad == "integridad":
        def clave(f):
            return (f["residual_pct"], -f["entrega_correcta_pct"],
                    f["bits_por_trama"])
    else:
        def clave(f):
            return (-f["entrega_correcta_pct"], f["residual_pct"],
                    f["bits_por_trama"])
    return min(filas, key=clave)["modo"]


def decisiones(tabla):
    filas = []
    casos = dict.fromkeys(
        (f["escenario"], f["ber"]) for f in tabla if f["ber"] > 0)
    for escenario, ber in casos:
        grupo = [f for f in tabla
                 if f["escenario"] == escenario and f["ber"] == ber]
        filas.append({"escenario": escenario, "ber": ber,
                      "primero_integridad": elegir(grupo, "integridad"),
                      "primero_entrega": elegir(grupo, "entrega")})
    return filas


def recorrido(registro):
    """Un registro desde la medición hasta el informe del receptor."""
    r = registro
    campos = decodificar(r["trama"])
    lineas = [
        "RECORRIDO DE EXTREMO A EXTREMO",
        f"1. Medición   id {r['id']}, {r['servicio']}, "
        f"latencia {r['latencia_ms']} ms, errores {r['error_pct']} %",
        f"2. Estado X   {r['x']}",
        f"3. Monitor    latencia {r['latencia_obs_ms']} ms, errores "
        f"{r['error_obs_pct']} % -> alerta Y {r['y']}",
        f"4. Trama      {r['trama']} = {campos}",
        "5. Protección, canal y receptor"]
    for modo in MODOS:
        enviada = codificar(modo, r["trama"])
        casos = canal.escenarios(modo)
        for nombre in ("sin_error", "un_bit", "dos_bits_mismo_bloque"):
            posiciones = casos[nombre]
            recibida = alterar(enviada, *posiciones)
            salida = recibir(modo, recibida)
            if salida["datos"] is None:
                informe = "ALERTA DE CORRUPCION, no se entrega estado"
            else:
                estado = decodificar(salida["datos"])["estado"]
                exacto = "igual" if salida["datos"] == r["trama"] else "DISTINTO"
                informe = f"estado entregado {estado}, dato {exacto} al original"
            lineas += [f"  {modo} {nombre} posiciones {posiciones}",
                       f"     enviada  {enviada}",
                       f"     recibida {recibida}",
                       f"     {salida['decision']}: {informe}"]
    return lineas


def main():
    config = cargar()
    resultados = RUTA_CONFIG.parent / "resultados"
    tablas, trazas = resultados / "tablas", resultados / "trazas"
    tablas.mkdir(parents=True, exist_ok=True)
    trazas.mkdir(parents=True, exist_ok=True)

    tabla, informacion = [], []
    for nombre, variante in escenarios_sensibilidad(config).items():
        registros = generar(variante)
        resumen = experimento_ber(variante, registros)[0]
        verificar(resumen)
        tabla += criterios(nombre, resumen)
        m = medidas(contar(registros, ESTADOS, ALERTAS), ESTADOS, ALERTAS)
        control = controlar(registros)
        informacion.append({
            "escenario": nombre,
            "H(X)": round(m["H(X)"], 6), "H(X|Y)": round(m["H(X|Y)"], 6),
            "I(X;Y)": round(m["I(X;Y)"], 6),
            "falsos_positivos": control["falsos_positivos"],
            "falsos_negativos": control["falsos_negativos"]})

    elegidos = decisiones(tabla)
    guardar(tabla, tablas / "sensibilidad.csv")
    guardar(informacion, tablas / "sensibilidad_informacion.csv")
    guardar(elegidos, tablas / "decision.csv")

    base = generar(config)
    ejemplo = next(r for r in base if r["x"] == "no_disponible")
    (trazas / "extremo_a_extremo.txt").write_text(
        "\n".join(recorrido(ejemplo)) + "\n", encoding="utf-8")

    for titulo, filas in (("INFORMACION", informacion), ("DECISION", elegidos)):
        print(titulo)
        columnas = list(filas[0])
        print("".join(f"{c:>20}" for c in columnas))
        for fila in filas:
            print("".join(f"{fila[c]!s:>20}" for c in columnas))
    print("Creados: sensibilidad.csv, sensibilidad_informacion.csv, "
          "decision.csv y extremo_a_extremo.txt")


if __name__ == "__main__":
    main()
