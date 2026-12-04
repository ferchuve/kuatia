import hashlib
from datetime import datetime
from urllib.parse import parse_qsl, urlsplit

import pytest

from kuatia import qr

DATOS = dict(
    cdc="01444444017001001001452822017012515873260988",
    fecha_emision="2017-01-25T10:11:00",
    total=150000,
    total_iva=13636,
    cantidad_items=2,
    digest_value="dGVzdERpZ2VzdA==",
    id_csc="0001",
    csc="ABCD0000000000000000000000000000",
    ruc_receptor="80012345",
)


def test_estructura_y_orden():
    url = qr.generar_url(**DATOS)
    assert url.startswith(qr.URL_PRODUCCION)
    claves = [k for k, _ in parse_qsl(urlsplit(url).query)]
    assert claves == [
        "nVersion", "Id", "dFeEmiDE", "dRucRec", "dTotGralOpe",
        "dTotIVA", "cItems", "DigestValue", "IdCSC", "cHashQR",
    ]


def test_fecha_y_digest_en_hexadecimal():
    params = dict(parse_qsl(urlsplit(qr.generar_url(**DATOS)).query))
    assert bytes.fromhex(params["dFeEmiDE"]).decode() == DATOS["fecha_emision"]
    assert bytes.fromhex(params["DigestValue"]).decode() == DATOS["digest_value"]


def test_hash_es_sha256_de_parametros_mas_csc():
    url = qr.generar_url(**DATOS)
    consulta = urlsplit(url).query
    sin_hash, _, hash_qr = consulta.rpartition("&cHashQR=")
    esperado = hashlib.sha256((sin_hash + DATOS["csc"]).encode()).hexdigest()
    assert hash_qr == esperado


def test_no_contribuyente_usa_dNumIDRec():
    datos = {**DATOS, "ruc_receptor": None, "documento_receptor": "1234567"}
    assert "dNumIDRec=1234567" in qr.generar_url(**datos)


def test_ambiente_test():
    assert qr.generar_url(**DATOS, ambiente="test").startswith(qr.URL_TEST)


def test_datetime_como_fecha():
    a = qr.generar_url(**DATOS)
    b = qr.generar_url(**{**DATOS, "fecha_emision": datetime(2017, 1, 25, 10, 11)})
    assert a == b


def test_montos_sin_decimales_sobrantes():
    url = qr.generar_url(**{**DATOS, "total": 150000.0, "total_iva": "13636"})
    assert "dTotGralOpe=150000&" in url and "dTotIVA=13636&" in url


def test_errores():
    with pytest.raises(ValueError):
        qr.generar_url(**{**DATOS, "documento_receptor": "1"})
    with pytest.raises(ValueError):
        qr.generar_url(**DATOS, ambiente="otro")
