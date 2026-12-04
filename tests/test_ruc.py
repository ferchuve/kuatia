import pytest

from kuatia import ruc


def test_ejemplo_manual_tecnico():
    # RUC del ejemplo oficial del Manual Técnico del SIFEN
    assert ruc.calcular_dv("44444401") == 7
    assert ruc.es_valido("44444401-7")


def test_dv_incorrecto():
    assert not ruc.es_valido("44444401-6")


def test_formatear():
    assert ruc.formatear("44444401") == "44444401-7"
    assert ruc.formatear(44444401) == "44444401-7"


def test_ignora_puntos_y_espacios():
    assert ruc.es_valido(" 4.444.4401-7 ")


def test_ruc_con_letra_usa_ascii():
    # La letra se reemplaza por su código ASCII antes del cálculo
    from kuatia._mod11 import digito_verificador

    assert ruc.calcular_dv("1234567A") == digito_verificador("123456765")


def test_minusculas_igual_que_mayusculas():
    assert ruc.calcular_dv("1234567a") == ruc.calcular_dv("1234567A")


@pytest.mark.parametrize("malo", ["", "abc-", "123456789-1", "4444-12", "sin guion"])
def test_formatos_invalidos(malo):
    assert not ruc.es_valido(malo)


def test_separar():
    assert ruc.separar("80012345-0") == ("80012345", 0)
    with pytest.raises(ValueError):
        ruc.separar("80012345")
