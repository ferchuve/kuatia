import pytest

from kuatia import documento, montos


@pytest.mark.parametrize(
    "numero,texto",
    [
        (0, "cero"),
        (1, "uno"),
        (15, "quince"),
        (16, "dieciséis"),
        (21, "veintiuno"),
        (22, "veintidós"),
        (31, "treinta y uno"),
        (100, "cien"),
        (101, "ciento uno"),
        (500, "quinientos"),
        (1000, "mil"),
        (1001, "mil uno"),
        (21000, "veintiún mil"),
        (101000, "ciento un mil"),
        (1_000_000, "un millón"),
        (2_500_000, "dos millones quinientos mil"),
        (1_000_000_000, "mil millones"),
        (1_000_000_000_000, "un billón"),
        (-5, "menos cinco"),
    ],
)
def test_numero_a_letras(numero, texto):
    assert montos.numero_a_letras(numero) == texto


@pytest.mark.parametrize(
    "monto,texto",
    [
        (1, "UN GUARANÍ"),
        (30000, "TREINTA MIL GUARANÍES"),
        (1_250_000, "UN MILLÓN DOSCIENTOS CINCUENTA MIL GUARANÍES"),
        (2_000_000, "DOS MILLONES DE GUARANÍES"),
        (21_000_000, "VEINTIÚN MILLONES DE GUARANÍES"),
        (1_000_001, "UN MILLÓN UN GUARANÍES"),
    ],
)
def test_monto_en_letras(monto, texto):
    assert montos.monto_en_letras(monto) == texto


def test_monto_en_letras_otra_moneda():
    assert montos.monto_en_letras(5, moneda="dólares", mayusculas=False) == "cinco dólares"


def test_formatear_guaranies():
    assert montos.formatear_guaranies(1250000) == "Gs. 1.250.000"
    assert montos.formatear_guaranies(999.5) == "Gs. 1.000"
    assert montos.formatear_guaranies(-30000, prefijo="₲ ") == "-₲ 30.000"


def test_liquidar_iva():
    assert montos.liquidar_iva(110000) == montos.LiquidacionIVA(110000, 100000, 10000, 10)
    assert montos.liquidar_iva(105000, tasa=5) == montos.LiquidacionIVA(105000, 100000, 5000, 5)
    assert montos.liquidar_iva(50000, tasa=0).iva == 0
    liq = montos.liquidar_iva(30000)
    assert liq.gravado + liq.iva == 30000
    with pytest.raises(ValueError):
        montos.liquidar_iva(1000, tasa=7)


def test_numero_comprobante():
    assert documento.formatear_numero(1, 1, 123) == "001-001-0000123"
    n = documento.parsear_numero("001-002-0000009")
    assert str(n.siguiente()) == "001-002-0000010"
    with pytest.raises(ValueError):
        documento.parsear_numero("1-1")
    with pytest.raises(ValueError):
        documento.parsear_numero("0-1-1")
    with pytest.raises(ValueError):
        documento.parsear_numero("1-1-9999999").siguiente()


def test_timbrado():
    assert documento.es_timbrado_valido("12345678")
    assert not documento.es_timbrado_valido("02345678")
    assert not documento.es_timbrado_valido("1234567")
