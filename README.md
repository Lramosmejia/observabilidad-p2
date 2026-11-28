# Observabilidad de microservicios y alertas API

Proyecto integrador de Teoría de la Información (Propuesta 2). Prototipo
académico con datos 100 % sintéticos.

**Pregunta:** ¿qué esquema protege mejor un aviso operativo cuando la
retransmisión no es inmediata?

## Requisitos

- Windows (verificado con 64 bits)
- Python 3.14 y Git
- Librerías de `requirements.txt`

## Instalación

Descargue o clone el repositorio, abra PowerShell en su carpeta y ejecute:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si Windows bloquea la activación:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`

## Ejecución (en este orden)

| Comando | Resultado |
|---|---|
| `python -m observabilidad` | Datos y medidas de información |
| `python -m observabilidad.trazas` | Ejemplos de paridad, CRC y Hamming |
| `python -m observabilidad.receptor` | Demostración de la política del receptor |
| `python -m observabilidad.experimentos` | Escenarios, BER y matriz |
| `python -m observabilidad.graficas` | Cuatro figuras |
| `python -m pytest` | Pruebas unitarias |

## Parámetros

Están en `config.json`: semillas, cantidad de registros, servicios, umbrales,
ruido del monitor y valores de BER. La semilla del canal de cada BER es
`semilla_canal` más su posición en la lista (desde 0).

## Estructura

| Carpeta | Contenido |
|---|---|
| `observabilidad/` | Código |
| `tests/` | Pruebas |
| `datos/` | CSV y diccionario |
| `resultados/` | Tablas, trazas y gráficas |

## Protección comparada

| Modo | Mecanismo | Bits | Receptor |
|---|---|---|---|
| M0 | Ninguno | 16 | Acepta |
| M1 | Paridad par por byte | 18 | Descarta si falla |
| M2 | CRC-8 | 24 | Descarta si falla |
| M3 | Hamming (7,4) | 28 | Corrige |
| M4 | CRC-8 y Hamming (7,4) | 42 | Corrige y verifica |

## Limitaciones

- Umbrales y distribuciones son supuestos de simulación.
- El canal invierte cada bit de forma independiente.
- La latencia se satura en el valor 63 (3150 ms o más).
- Cero errores en una muestra no garantiza cero errores en general.
- No es un sistema de producción.

## Análisis de sensibilidad

`python -m observabilidad.analisis`
