"""URL del código QR del KuDE (representación gráfica del DE).

Implementa el armado descrito en el Manual Técnico del SIFEN: los
parámetros se concatenan en orden, la fecha y el DigestValue van en
hexadecimal, y ``cHashQR`` es el SHA-256 (en hex) de esa cadena seguida
del CSC.
"""

from __future__ import annotations

import hashlib
from datetime import datetime
from decimal import Decimal

__all__ = ["URL_PRODUCCION", "URL_TEST", "generar_url"]

URL_PRODUCCION = "https://ekuatia.set.gov.py/consultas/qr?"
URL_TEST = "https://ekuatia.set.gov.py/consultas-test/qr?"


def _hex(texto: str) -> str:
    return texto.encode("utf-8").hex()


def _numero(valor: int | float | str | Decimal) -> str:
    """Representa el monto tal como figura en el XML (sin ceros sobrantes)."""
    if isinstance(valor, str):
        return valor
    d = Decimal(str(valor))
    if d == d.to_integral_value():
        return str(int(d))
    return format(d.normalize(), "f")


def generar_url(
    *,
    cdc: str,
    fecha_emision: datetime | str,
    total: int | float | str | Decimal,
    total_iva: int | float | str | Decimal,
    cantidad_items: int,
    digest_value: str,
    id_csc: str | int,
    csc: str,
    ruc_receptor: str | None = None,
    documento_receptor: str | None = None,
    version: str | int = 150,
    ambiente: str = "produccion",
) -> str:
    """Arma la URL del QR para imprimir en el KuDE.

    - ``cdc``: Id del DE (44 dígitos).
    - ``fecha_emision``: valor de ``dFeEmiDE`` (``"2026-12-04T10:30:00"``).
    - ``total`` / ``total_iva``: ``dTotGralOpe`` y ``dTotIVA``.
    - ``digest_value``: ``DigestValue`` de la firma del XML (base64).
    - ``id_csc`` / ``csc``: credenciales que entrega la DNIT.
    - ``ruc_receptor`` (contribuyente, sin DV) **o** ``documento_receptor``
      (no contribuyente).
    - ``ambiente``: ``"produccion"`` o ``"test"``.
    """
    if (ruc_receptor is None) == (documento_receptor is None):
        raise ValueError("Indicá ruc_receptor o documento_receptor (solo uno)")
    if ambiente not in ("produccion", "test"):
        raise ValueError("ambiente debe ser 'produccion' o 'test'")
    if not csc:
        raise ValueError("Falta el CSC")

    if isinstance(fecha_emision, datetime):
        fecha_emision = fecha_emision.strftime("%Y-%m-%dT%H:%M:%S")

    id_csc_txt = str(id_csc).zfill(4)

    partes = [
        f"nVersion={version}",
        f"Id={cdc}",
        f"dFeEmiDE={_hex(fecha_emision)}",
        f"dRucRec={ruc_receptor}"
        if ruc_receptor is not None
        else f"dNumIDRec={documento_receptor}",
        f"dTotGralOpe={_numero(total)}",
        f"dTotIVA={_numero(total_iva)}",
        f"cItems={int(cantidad_items)}",
        f"DigestValue={_hex(digest_value)}",
        f"IdCSC={id_csc_txt}",
    ]
    cadena = "&".join(partes)
    hash_qr = hashlib.sha256((cadena + csc).encode("utf-8")).hexdigest()
    base = URL_PRODUCCION if ambiente == "produccion" else URL_TEST
    return f"{base}{cadena}&cHashQR={hash_qr}"
