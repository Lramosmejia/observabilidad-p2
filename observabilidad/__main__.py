"""Punto de entrada: python -m observabilidad"""
from observabilidad.configuracion import cargar


def main():
    config = cargar()
    print("Configuración válida")
    print(f"Servicios: {len(config['servicios'])}")
    print(f"Registros: {config['registros']}")
    print(f"Semilla de datos: {config['semilla_datos']}")
    print(f"Tasas de error (BER): {config['experimento']['ber']}")


if __name__ == "__main__":
    main()
