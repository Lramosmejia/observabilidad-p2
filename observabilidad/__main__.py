"""Punto de entrada: python -m observabilidad"""
import json

from observabilidad.configuracion import RUTA_CONFIG, cargar
from observabilidad.simulador import (
    controlar, generar, guardar_datos, guardar_diccionario)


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


if __name__ == "__main__":
    main()
