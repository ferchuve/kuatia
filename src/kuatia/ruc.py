"""Validación y formato de RUC paraguayos."""

from __future__ import annotations

import re

from ._mod11 import digito_verificador

__all__ = ["calcular_dv", "es_valido", "formatear", "separar"]

_PATRON_BASE = re.compile(r"^[0-9A-Za-z]{1,8}$")


def _limpiar(ruc: str) -> str:
    return re.sub(r"[\s.]", "", str(ruc)).upper()


def calcular_dv(ruc_base: str | int) -> int:
    """Devuelve el dígito verificador de un RUC sin DV.

    >>> calcular_dv("80012345")
    0
    """
    base = _limpiar(str(ruc_base))
    if not _PATRON_BASE.match(base):
        raise ValueError(f"RUC base inválido: {ruc_base!r}")
    return digito_verificador(base)


def separar(ruc: str) -> tuple[str, int]:
    """Separa ``"80012345-0"`` en ``("80012345", 0)``.

    Lanza ``ValueError`` si no tiene guion o el formato es incorrecto.
    """
    limpio = _limpiar(ruc)
    if "-" not in limpio:
        raise ValueError(f"El RUC debe incluir el dígito verificador: {ruc!r}")
    base, _, dv = limpio.rpartition("-")
    if not _PATRON_BASE.match(base) or not dv.isdigit() or len(dv) != 1:
        raise ValueError(f"Formato de RUC inválido: {ruc!r}")
    return base, int(dv)


def es_valido(ruc: str) -> bool:
    """Indica si un RUC con DV (``"80012345-0"``) es correcto."""
    try:
        base, dv = separar(ruc)
    except ValueError:
        return False
    return calcular_dv(base) == dv


def formatear(ruc_base: str | int) -> str:
    """Agrega el DV a un RUC base: ``"80012345"`` → ``"80012345-0"``."""
    base = _limpiar(str(ruc_base))
    return f"{base}-{calcular_dv(base)}"
