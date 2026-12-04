"""kuatia — utilidades para la facturación electrónica de Paraguay (SIFEN).

Biblioteca liviana, sin dependencias, para:

- calcular y validar el dígito verificador del RUC,
- generar, validar y descomponer el CDC de 44 dígitos,
- armar la URL del código QR del KuDE,
- escribir montos en letras, formatear guaraníes y liquidar el IVA,
- manejar números de comprobante y timbrados.

Proyecto comunitario, no oficial ni afiliado a la DNIT.
"""

from . import cdc, documento, montos, qr, ruc, tablas
from .montos import formatear_guaranies, liquidar_iva, monto_en_letras, numero_a_letras

__version__ = "0.2.0"

__all__ = [
    "cdc",
    "documento",
    "montos",
    "qr",
    "ruc",
    "tablas",
    "formatear_guaranies",
    "liquidar_iva",
    "monto_en_letras",
    "numero_a_letras",
    "__version__",
]
