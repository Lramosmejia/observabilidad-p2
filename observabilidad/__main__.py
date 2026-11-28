"""Punto de entrada: python -m observabilidad"""
import json

from observabilidad.configuracion import RUTA_CONFIG, cargar
from observabilidad.informacion import contar, medidas
from observabilidad.reportes import guardar_informacion
from observabilidad.simulador import (
    ALERTAS, controlar, generar, guardar_datos, guardar_diccionario)
from observabilidad.trama import ESTADOS


def main():
    config = cargar()
    raiz = RUTA_CONFIG.parent
    datos = raiz / "datos"
    tablas = raiz / "resultados" / "tablas"
    datos.mkdir(exist_ok=True)
    tablas.mkdir(parents=True, exist_ok=True)

    registros = generar(config)
    guardar_datos(registros, datos / "datos.csv")
    guardar_diccionario(datos / "diccionario.csv")

    control = json.dumps(controlar(registros), indent=2, ensure_ascii=False)
    (tablas / "control_datos.json").write_text(control, encoding="utf-8")
    print(control)

    conteos = contar(registros, ESTADOS, ALERTAS)
    resultado = medidas(conteos, ESTADOS, ALERTAS)
    resumen = guardar_informacion(
        resultado, conteos, ESTADOS, ALERTAS, tablas)
    print(json.dumps(resumen, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
