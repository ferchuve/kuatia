from datetime import date, datetime

import pytest

from kuatia import cdc

EJEMPLO = "01444444017001001001452822017012515873260988"  # Manual Técnico SIFEN


def test_ejemplo_oficial_es_valido():
    assert cdc.es_valido(EJEMPLO)


def test_generar_reproduce_ejemplo_oficial():
    generado = cdc.generar(
        tipo_documento=1,
        ruc="44444401-7",
        establecimiento=1,
        punto_expedicion=1,
        numero=14528,
        tipo_contribuyente=2,
        fecha_emision=date(2017, 1, 25),
        codigo_seguridad="587326098",
    )
    assert generado == EJEMPLO


def test_parsear():
    p = cdc.parsear(EJEMPLO)
    assert p.tipo_documento == 1
    assert p.descripcion_tipo == "Factura electrónica"
    assert p.ruc == "44444401-7"
    assert p.numero_documento == "001-001-0014528"
    assert p.tipo_contribuyente == 2
    assert p.fecha_emision == date(2017, 1, 25)
    assert p.tipo_emision == 1
    assert p.codigo_seguridad == "587326098"
    assert p.dv == 8
    assert str(p) == EJEMPLO


def test_acepta_formato_impreso():
    assert cdc.es_valido(cdc.formatear(EJEMPLO))
    assert cdc.formatear(EJEMPLO).startswith("0144 4444 0170")


def test_detecta_digito_mal_copiado():
    malo = EJEMPLO[:20] + ("9" if EJEMPLO[20] != "9" else "8") + EJEMPLO[21:]
    assert not cdc.es_valido(malo)
    with pytest.raises(ValueError, match="Dígito verificador"):
        cdc.parsear(malo)


def test_largo_incorrecto():
    assert not cdc.es_valido(EJEMPLO[:-1])


def test_fecha_y_datetime_y_texto_dan_lo_mismo():
    base = dict(
        tipo_documento=5, ruc="44444401-7", establecimiento="002",
        punto_expedicion="003", numero=1, tipo_contribuyente=1,
        codigo_seguridad=123,
    )
    a = cdc.generar(fecha_emision=date(2026, 12, 4), **base)
    b = cdc.generar(fecha_emision=datetime(2026, 12, 4, 10, 30), **base)
    c = cdc.generar(fecha_emision="2026-12-04T10:30:00", **base)
    assert a == b == c
    assert cdc.es_valido(a)
    assert cdc.parsear(a).codigo_seguridad == "000000123"


def test_codigo_seguridad_aleatorio():
    codigos = {cdc.codigo_seguridad() for _ in range(50)}
    assert all(len(x) == 9 and x.isdigit() and x != "000000000" for x in codigos)
    assert len(codigos) > 45


def test_generar_sin_codigo_produce_cdc_valido():
    valor = cdc.generar(
        tipo_documento=1, ruc="44444401-7", establecimiento=1, punto_expedicion=1,
        numero=99, tipo_contribuyente=2, fecha_emision="2026-12-04",
    )
    assert len(valor) == 44 and cdc.es_valido(valor)


@pytest.mark.parametrize(
    "cambio",
    [
        {"tipo_documento": 9},
        {"tipo_contribuyente": 3},
        {"tipo_emision": 3},
        {"numero": 12345678},
        {"ruc": "44444401"},
        {"establecimiento": "1a"},
    ],
)
def test_datos_invalidos(cambio):
    datos = dict(
        tipo_documento=1, ruc="44444401-7", establecimiento=1, punto_expedicion=1,
        numero=1, tipo_contribuyente=2, fecha_emision="2026-12-04",
    )
    datos.update(cambio)
    with pytest.raises(ValueError):
        cdc.generar(**datos)
