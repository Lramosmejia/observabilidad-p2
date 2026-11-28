"""Lee config.json y comprueba que sus valores tengan sentido."""
import json
import math
from pathlib import Path

RUTA_CONFIG = Path(__file__).resolve().parent.parent / "config.json"


def validar(config):
    """Devuelve la configuración o lanza ValueError si algo está mal."""
    total = sum(c["probabilidad"] for c in config["condiciones"])
    if not math.isclose(total, 1.0, abs_tol=1e-9):
        raise ValueError(f"Las probabilidades suman {total}, deben sumar 1")
    if config["registros"] < 200:
        raise ValueError("La guía exige al menos 200 registros")
    if config["experimento"]["tramas"] > config["registros"]:
        raise ValueError("Hay menos registros que tramas del experimento")
    ids = [s["id"] for s in config["servicios"]]
    if len(ids) != len(set(ids)) or not all(0 <= i <= 15 for i in ids):
        raise ValueError("Cada servicio necesita un id único entre 0 y 15")
    return config


def cargar(ruta=RUTA_CONFIG):
    """Carga y valida el archivo de configuración."""
    # utf-8-sig acepta archivos UTF-8 con o sin la marca inicial de Windows.
    texto = Path(ruta).read_text(encoding="utf-8-sig")
    return validar(json.loads(texto))
