"""Tablas de códigos del SIFEN: geografía, unidades de medida, monedas y más.

Los datos provienen del proyecto facturacionelectronicapy-xmlgen (licencia
MIT, © Marcos Silva / TIPS S.A.), que los toma del Manual Técnico del SIFEN.

>>> ciudad = buscar_ciudades("villa elisa")[0]
>>> ciudad["distrito"], distrito(ciudad["distrito"])["departamento"]
(165, 12)
>>> departamento(12)["descripcion"]
'CENTRAL'
"""

from __future__ import annotations

import json
import unicodedata
from functools import lru_cache
from importlib import resources
from typing import Any

__all__ = [
    "TABLAS",
    "tabla",
    "departamento",
    "distrito",
    "ciudad",
    "unidad_medida",
    "moneda",
    "pais",
    "buscar_ciudades",
    "ubicacion",
]

TABLAS = (
    "departamentos",
    "distritos",
    "ciudades",
    "unidades_medida",
    "monedas",
    "paises",
    "documentos_identidad",
    "tipos_pago",
    "tipos_regimen",
    "motivos_nota_credito",
    "motivos_remision",
    "tipos_operacion",
)

Fila = dict[str, Any]


@lru_cache(maxsize=None)
def _cargar(nombre: str) -> tuple[Fila, ...]:
    if nombre not in TABLAS:
        raise KeyError(f"Tabla desconocida: {nombre!r}. Disponibles: {', '.join(TABLAS)}")
    texto = resources.files("kuatia.datos").joinpath(f"{nombre}.json").read_text("utf-8")
    return tuple(json.loads(texto))


@lru_cache(maxsize=None)
def _indice(nombre: str) -> dict[Any, Fila]:
    return {str(f["codigo"]).upper(): f for f in _cargar(nombre)}


def tabla(nombre: str) -> list[Fila]:
    """Devuelve una copia de la tabla completa (lista de diccionarios)."""
    return [dict(f) for f in _cargar(nombre)]


def _buscar(nombre: str, codigo: int | str) -> Fila:
    try:
        return dict(_indice(nombre)[str(codigo).strip().upper()])
    except KeyError:
        raise KeyError(f"Código {codigo!r} no existe en {nombre}") from None


def departamento(codigo: int) -> Fila:
    return _buscar("departamentos", codigo)


def distrito(codigo: int) -> Fila:
    return _buscar("distritos", codigo)


def ciudad(codigo: int) -> Fila:
    return _buscar("ciudades", codigo)


def unidad_medida(codigo: int) -> Fila:
    """``unidad_medida(77)`` → ``{"codigo": 77, "representacion": "UNI", ...}``."""
    return _buscar("unidades_medida", codigo)


def moneda(codigo: str) -> Fila:
    """``moneda("PYG")`` → ``{"codigo": "PYG", "descripcion": "Guarani"}``."""
    return _buscar("monedas", codigo)


def pais(codigo: str) -> Fila:
    return _buscar("paises", codigo)


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(sin_tildes.upper().split())


def buscar_ciudades(texto: str, departamento: int | None = None) -> list[Fila]:
    """Busca ciudades por nombre, sin importar tildes ni mayúsculas.

    Primero devuelve las coincidencias exactas y después las parciales.
    """
    buscado = _normalizar(texto)
    if not buscado:
        return []
    exactas, parciales = [], []
    for fila in _cargar("ciudades"):
        if departamento is not None and distrito(fila["distrito"])["departamento"] != departamento:
            continue
        nombre = _normalizar(fila["descripcion"])
        if nombre == buscado:
            exactas.append(dict(fila))
        elif buscado in nombre:
            parciales.append(dict(fila))
    return exactas + parciales


def ubicacion(codigo_ciudad: int) -> dict[str, Fila]:
    """Ciudad, distrito y departamento de un código de ciudad.

    Útil para completar los campos cDepEmi, cDisEmi y cCiuEmi del XML.
    """
    c = ciudad(codigo_ciudad)
    d = distrito(c["distrito"])
    return {"ciudad": c, "distrito": d, "departamento": departamento(d["departamento"])}
