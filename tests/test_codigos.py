from itertools import combinations, product

from observabilidad import crc, hamming, paridad
from observabilidad.trazas import alterar

TRAMA = "0100100010100000"


def test_paridad_detecta_un_error_y_no_dos_en_el_mismo_byte():
    palabra = paridad.codificar(TRAMA)
    assert len(palabra) == 18
    assert paridad.decodificar(palabra) == (TRAMA, [])
    for p in range(1, 19):
        assert paridad.decodificar(alterar(palabra, p))[1]
    assert paridad.decodificar(alterar(palabra, 1, 2))[1] == []


def test_crc_vector_de_referencia():
    mensaje = "".join(f"{byte:08b}" for byte in b"123456789")
    assert crc.calcular(mensaje) == f"{0xF4:08b}"


def test_crc_intacta_y_errores_de_uno_y_dos_bits():
    palabra = crc.codificar(TRAMA)
    assert len(palabra) == 24
    assert crc.comprobar(palabra) == (TRAMA, "0" * 8)
    for cantidad in (1, 2):
        for posiciones in combinations(range(1, 25), cantidad):
            assert "1" in crc.comprobar(alterar(palabra, *posiciones))[1]


def test_crc_no_detecta_un_patron_del_generador():
    recibida = alterar(crc.codificar(TRAMA), 1, 7, 8, 9)
    datos, resto = crc.comprobar(recibida)
    assert resto == "0" * 8
    assert datos != TRAMA


def test_hamming_ejemplo():
    assert hamming.codificar_bloque("1011") == "0110011"


def test_hamming_corrige_cualquier_error_simple():
    for bits in product("01", repeat=4):
        datos = "".join(bits)
        palabra = hamming.codificar_bloque(datos)
        assert hamming.decodificar_bloque(palabra) == (datos, palabra, 0)
        for p in range(1, 8):
            salida = hamming.decodificar_bloque(alterar(palabra, p))
            assert salida == (datos, palabra, p)


def test_hamming_falla_con_dos_errores():
    for bits in product("01", repeat=4):
        datos = "".join(bits)
        palabra = hamming.codificar_bloque(datos)
        for a, b in combinations(range(1, 8), 2):
            assert hamming.decodificar_bloque(alterar(palabra, a, b))[0] != datos


def test_longitudes_y_ida_y_vuelta_de_m3_y_m4():
    m3 = hamming.codificar(TRAMA)
    m4 = hamming.codificar(crc.codificar(TRAMA))
    assert (len(m3), len(m4)) == (28, 42)
    assert hamming.decodificar(m3) == (TRAMA, [0] * 4)
    assert crc.comprobar(hamming.decodificar(m4)[0]) == (TRAMA, "0" * 8)
