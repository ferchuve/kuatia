"""Código de Control (CDC) de 44 dígitos del SIFEN.

Estructura según el Manual Técnico del SIFEN:

====  ===========================  ========
Pos.  Campo                        Largo
====  ===========================  ========
1     Tipo de documento (iTiDE)    2
3     RUC del emisor               8
11    DV del RUC                   1
12    Establecimiento              3
15    Punto de expedición          3
18    Número de documento          7
25    Tipo de contribuyente        1
26    Fecha de emisión (AAAAMMDD)  8
34    Tipo de emisión              1
35    Código de seguridad          9
44    Dígito verificador           1
====  ===========================  ========
"""

from __future__ import annotations

import re
import secrets
from dataclasses import dataclass
from datetime import date, datetime

from ._mod11 import digito_verificador
from .ruc import separar as _separar_ruc

__all__ = [
    "TIPOS_DOCUMENTO",
    "CDC",
    "generar",
    "parsear",
    "es_valido",
    "formatear",
    "codigo_seguridad",
]

TIPOS_DOCUMENTO = {
    1: "Factura electrónica",
    2: "Factura electrónica de exportación",
    3: "Factura electrónica de importación",
    4: "Autofactura electrónica",
    5: "Nota de crédito electrónica",
    6: "Nota de débito electrónica",
    7: "Nota de remisión electrónica",
    8: "Comprobante de retención electrónico",
}

TIPOS_CONTRIBUYENTE = {1: "Persona física", 2: "Persona jurídica"}
TIPOS_EMISION = {1: "Normal", 2: "Contingencia"}


@dataclass(frozen=True)
class CDC:
    """CDC descompuesto en sus campos."""

    tipo_documento: int
    ruc_emisor: str
    dv_emisor: int
    establecimiento: str
    punto_expedicion: str
    numero: str
    tipo_contribuyente: int
    fecha_emision: date
    tipo_emision: int
    codigo_seguridad: str
    dv: int

    @property
    def ruc(self) -> str:
        """RUC del emisor con DV y sin ceros a la izquierda."""
        return f"{self.ruc_emisor.lstrip('0') or '0'}-{self.dv_emisor}"

    @property
    def numero_documento(self) -> str:
        """Número en formato de impresión: ``001-001-0000123``."""
        return f"{self.establecimiento}-{self.punto_expedicion}-{self.numero}"

    @property
    def descripcion_tipo(self) -> str:
        return TIPOS_DOCUMENTO.get(self.tipo_documento, "Desconocido")

    def __str__(self) -> str:
        return (
            f"{self.tipo_documento:02d}{self.ruc_emisor}{self.dv_emisor}"
            f"{self.establecimiento}{self.punto_expedicion}{self.numero}"
            f"{self.tipo_contribuyente}{self.fecha_emision:%Y%m%d}"
            f"{self.tipo_emision}{self.codigo_seguridad}{self.dv}"
        )


def codigo_seguridad() -> str:
    """Genera un código de seguridad aleatorio de 9 dígitos.

    Usa ``secrets`` (aleatoriedad criptográfica) porque el código protege
    la consulta pública del documento.
    """
    return f"{secrets.randbelow(10**9 - 1) + 1:09d}"


_nuevo_codigo_seguridad = codigo_seguridad


def _solo_digitos(valor: str | int, largo: int, campo: str) -> str:
    texto = str(valor).strip()
    if not texto.isdigit():
        raise ValueError(f"{campo} debe ser numérico: {valor!r}")
    if len(texto) > largo:
        raise ValueError(f"{campo} admite hasta {largo} dígitos: {valor!r}")
    return texto.zfill(largo)


def generar(
    *,
    tipo_documento: int,
    ruc: str,
    establecimiento: str | int,
    punto_expedicion: str | int,
    numero: str | int,
    tipo_contribuyente: int,
    fecha_emision: date | datetime | str,
    tipo_emision: int = 1,
    codigo_seguridad: str | int | None = None,
) -> str:
    """Genera un CDC de 44 dígitos.

    ``ruc`` debe incluir el DV (``"80012345-0"``). ``fecha_emision`` acepta
    ``date``, ``datetime`` o un texto ISO (``"2026-12-04"``). Si no se pasa
    ``codigo_seguridad``, se genera uno aleatorio.
    """
    if tipo_documento not in TIPOS_DOCUMENTO:
        raise ValueError(f"Tipo de documento desconocido: {tipo_documento}")
    if tipo_contribuyente not in TIPOS_CONTRIBUYENTE:
        raise ValueError("tipo_contribuyente debe ser 1 (física) o 2 (jurídica)")
    if tipo_emision not in TIPOS_EMISION:
        raise ValueError("tipo_emision debe ser 1 (normal) o 2 (contingencia)")

    ruc_base, dv_ruc = _separar_ruc(ruc)
    if len(ruc_base) > 8:
        raise ValueError(f"RUC demasiado largo: {ruc!r}")

    if isinstance(fecha_emision, str):
        fecha_emision = date.fromisoformat(fecha_emision[:10])
    elif isinstance(fecha_emision, datetime):
        fecha_emision = fecha_emision.date()

    if codigo_seguridad is None:
        codigo_seguridad = _nuevo_codigo_seguridad()
    cod_seg = _solo_digitos(codigo_seguridad, 9, "codigo_seguridad")

    cuerpo = (
        f"{tipo_documento:02d}"
        f"{ruc_base.zfill(8)}"
        f"{dv_ruc}"
        f"{_solo_digitos(establecimiento, 3, 'establecimiento')}"
        f"{_solo_digitos(punto_expedicion, 3, 'punto_expedicion')}"
        f"{_solo_digitos(numero, 7, 'numero')}"
        f"{tipo_contribuyente}"
        f"{fecha_emision:%Y%m%d}"
        f"{tipo_emision}"
        f"{cod_seg}"
    )
    return cuerpo + str(digito_verificador(cuerpo))


def _limpiar(cdc: str) -> str:
    return re.sub(r"[\s.\-]", "", str(cdc))


def es_valido(cdc: str) -> bool:
    """Comprueba largo, dígitos, fecha y dígito verificador de un CDC.

    No consulta a la DNIT: solo detecta errores de tipeo o CDC mal armados.
    """
    try:
        parsear(cdc)
    except ValueError:
        return False
    return True


def parsear(cdc: str) -> CDC:
    """Descompone un CDC en sus campos. Lanza ``ValueError`` si es inválido.

    Acepta el CDC con espacios o guiones, tal como se imprime en el KuDE.
    """
    limpio = _limpiar(cdc)
    if len(limpio) != 44 or not limpio.isdigit():
        raise ValueError("El CDC debe tener exactamente 44 dígitos")
    dv_calculado = digito_verificador(limpio[:43])
    if dv_calculado != int(limpio[43]):
        raise ValueError(
            f"Dígito verificador incorrecto: es {limpio[43]}, debería ser {dv_calculado}"
        )
    try:
        fecha = datetime.strptime(limpio[25:33], "%Y%m%d").date()
    except ValueError as exc:
        raise ValueError(f"Fecha de emisión inválida en el CDC: {limpio[25:33]}") from exc

    return CDC(
        tipo_documento=int(limpio[0:2]),
        ruc_emisor=limpio[2:10],
        dv_emisor=int(limpio[10]),
        establecimiento=limpio[11:14],
        punto_expedicion=limpio[14:17],
        numero=limpio[17:24],
        tipo_contribuyente=int(limpio[24]),
        fecha_emision=fecha,
        tipo_emision=int(limpio[33]),
        codigo_seguridad=limpio[34:43],
        dv=int(limpio[43]),
    )


def formatear(cdc: str, separador: str = " ") -> str:
    """Agrupa el CDC de a 4 dígitos, como se imprime en el KuDE."""
    limpio = _limpiar(cdc)
    return separador.join(limpio[i : i + 4] for i in range(0, len(limpio), 4))
