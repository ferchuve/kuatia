"""Número de comprobante (001-001-0000123) y timbrado."""

from __future__ import annotations

import re
from dataclasses import dataclass

__all__ = ["NumeroComprobante", "formatear_numero", "parsear_numero", "es_timbrado_valido"]

_PATRON = re.compile(r"^\s*(\d{1,3})\s*-\s*(\d{1,3})\s*-\s*(\d{1,7})\s*$")


@dataclass(frozen=True)
class NumeroComprobante:
    establecimiento: str
    punto_expedicion: str
    numero: str

    def __str__(self) -> str:
        return f"{self.establecimiento}-{self.punto_expedicion}-{self.numero}"

    def siguiente(self) -> "NumeroComprobante":
        """Devuelve el número siguiente (lanza error al pasar de 9.999.999)."""
        nuevo = int(self.numero) + 1
        if nuevo > 9_999_999:
            raise ValueError("Se alcanzó el último número del punto de expedición")
        return NumeroComprobante(self.establecimiento, self.punto_expedicion, f"{nuevo:07d}")


def formatear_numero(establecimiento: int | str, punto: int | str, numero: int | str) -> str:
    """``formatear_numero(1, 1, 123)`` → ``"001-001-0000123"``."""
    return str(parsear_numero(f"{establecimiento}-{punto}-{numero}"))


def parsear_numero(texto: str) -> NumeroComprobante:
    """Interpreta ``"1-1-123"`` o ``"001-001-0000123"``."""
    coincidencia = _PATRON.match(str(texto))
    if not coincidencia:
        raise ValueError(f"Número de comprobante inválido: {texto!r}")
    est, pun, num = coincidencia.groups()
    if int(est) == 0 or int(pun) == 0 or int(num) == 0:
        raise ValueError("Establecimiento, punto y número deben ser mayores a cero")
    return NumeroComprobante(est.zfill(3), pun.zfill(3), num.zfill(7))


def es_timbrado_valido(timbrado: str | int) -> bool:
    """El timbrado es un número de 8 dígitos que no empieza en cero."""
    texto = str(timbrado).strip()
    return len(texto) == 8 and texto.isdigit() and texto[0] != "0"
