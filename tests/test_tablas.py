import pytest

from kuatia import tablas


def test_todas_las_tablas_cargan():
    for nombre in tablas.TABLAS:
        filas = tablas.tabla(nombre)
        assert filas and all("codigo" in f and "descripcion" in f for f in filas)


def test_cantidades():
    assert len(tablas.tabla("departamentos")) == 18
    assert len(tablas.tabla("distritos")) > 250
    assert len(tablas.tabla("ciudades")) > 6000


def test_geografia_es_coherente():
    deps = {f["codigo"] for f in tablas.tabla("departamentos")}
    dists = {f["codigo"]: f for f in tablas.tabla("distritos")}
    assert all(d["departamento"] in deps for d in dists.values())
    assert all(c["distrito"] in dists for c in tablas.tabla("ciudades"))


def test_villa_elisa():
    resultado = tablas.buscar_ciudades("Villa Elisa")
    assert resultado[0]["descripcion"] == "VILLA ELISA"
    ub = tablas.ubicacion(resultado[0]["codigo"])
    assert ub["departamento"]["descripcion"] == "CENTRAL"
    assert ub["distrito"]["descripcion"] == "VILLA ELISA"


def test_busqueda_sin_tildes_y_por_departamento():
    assert tablas.buscar_ciudades("asunción")
    assert all(
        tablas.distrito(c["distrito"])["departamento"] == 12
        for c in tablas.buscar_ciudades("san", departamento=12)
    )
    assert tablas.buscar_ciudades("   ") == []


def test_unidades_y_monedas():
    assert tablas.unidad_medida(77)["representacion"] == "UNI"
    assert tablas.moneda("pyg")["codigo"] == "PYG"
    assert tablas.pais("PRY")


def test_codigo_inexistente():
    with pytest.raises(KeyError):
        tablas.departamento(99)
    with pytest.raises(KeyError):
        tablas.tabla("no_existe")


def test_copias_no_modifican_la_tabla():
    tablas.departamento(12)["descripcion"] = "X"
    assert tablas.departamento(12)["descripcion"] == "CENTRAL"
