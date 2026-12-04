"""Montos en guaraníes: formato, número a letras e IVA incluido."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

__all__ = [
    "formatear_guaranies",
    "numero_a_letras",
    "monto_en_letras",
    "liquidar_iva",
    "LiquidacionIVA",
]

_UNIDADES = [
    "cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho",
    "nueve", "diez", "once", "doce", "trece", "catorce", "quince", "dieciséis",
    "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno", "veintidós",
    "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete",
    "veintiocho", "veintinueve",
]
_DECENAS = {
    3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta",
    7: "setenta", 8: "ochenta", 9: "noventa",
}
_CENTENAS = {
    1: "ciento", 2: "doscientos", 3: "trescientos", 4: "cuatrocientos",
    5: "quinientos", 6: "seiscientos", 7: "setecientos", 8: "ochocientos",
    9: "novecientos",
}
_ESCALAS = [
    (10**12, "billón", "billones"),
    (10**6, "millón", "millones"),
]


def formatear_guaranies(monto: int | float | Decimal, prefijo: str = "Gs. ") -> str:
    """Formatea con punto de miles: ``1250000`` → ``"Gs. 1.250.000"``.

    El guaraní no usa decimales; el monto se redondea al entero más cercano.
    """
    entero = int(Decimal(str(monto)).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    signo = "-" if entero < 0 else ""
    return f"{signo}{prefijo}{abs(entero):,}".replace(",", ".")


def _menor_a_mil(n: int, apocopar: bool) -> str:
    """Convierte 0 < n < 1000. ``apocopar`` usa "un"/"veintiún" (antes de sustantivo)."""
    if n == 100:
        return "cien"
    palabras = []
    centenas, resto = divmod(n, 100)
    if centenas:
        palabras.append(_CENTENAS[centenas])
    if resto:
        if resto < 30:
            texto = _UNIDADES[resto]
        else:
            decenas, unidades = divmod(resto, 10)
            texto = _DECENAS[decenas]
            if unidades:
                texto += " y " + _UNIDADES[unidades]
        if apocopar:
            if texto.endswith("veintiuno"):
                texto = texto[:-9] + "veintiún"
            elif texto.endswith("uno"):
                texto = texto[:-1]
        palabras.append(texto)
    return " ".join(palabras)


def _menor_a_millon(n: int, apocopar: bool) -> str:
    miles, resto = divmod(n, 1000)
    partes = []
    if miles == 1:
        partes.append("mil")
    elif miles > 1:
        partes.append(_menor_a_mil(miles, apocopar=True) + " mil")
    if resto:
        partes.append(_menor_a_mil(resto, apocopar))
    return " ".join(partes)


def numero_a_letras(numero: int, apocopar: bool = False) -> str:
    """Escribe un entero en letras (español).

    >>> numero_a_letras(1250000)
    'un millón doscientos cincuenta mil'
    >>> numero_a_letras(21)
    'veintiuno'
    >>> numero_a_letras(21, apocopar=True)
    'veintiún'
    """
    numero = int(numero)
    if numero < 0:
        return "menos " + numero_a_letras(-numero, apocopar)
    if numero == 0:
        return "cero"
    if numero >= 10**18:
        raise ValueError("Número demasiado grande")

    partes = []
    restante = numero
    for valor, singular, plural in _ESCALAS:
        cantidad, restante = divmod(restante, valor)
        if cantidad == 1:
            partes.append("un " + singular)
        elif cantidad > 1:
            partes.append(_menor_a_millon(cantidad, apocopar=True) + " " + plural)
    if restante:
        partes.append(_menor_a_millon(restante, apocopar))
    return " ".join(partes)


def monto_en_letras(
    monto: int | float | Decimal,
    moneda: str = "guaraníes",
    mayusculas: bool = True,
    moneda_singular: str = "guaraní",
) -> str:
    """Monto en letras para facturas, recibos y cheques.

    >>> monto_en_letras(1250000)
    'UN MILLÓN DOSCIENTOS CINCUENTA MIL GUARANÍES'
    >>> monto_en_letras(2000000)
    'DOS MILLONES DE GUARANÍES'
    """
    entero = int(Decimal(str(monto)).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    texto = numero_a_letras(entero, apocopar=True)
    if entero != 0 and entero % 10**6 == 0:
        texto += " de"
    texto = f"{texto} {moneda_singular if abs(entero) == 1 else moneda}"
    return texto.upper() if mayusculas else texto


@dataclass(frozen=True)
class LiquidacionIVA:
    total: int
    gravado: int
    iva: int
    tasa: int


def liquidar_iva(total: int | float | Decimal, tasa: int = 10) -> LiquidacionIVA:
    """Separa el IVA incluido en un precio, como se liquida en Paraguay.

    IVA 10 %: ``total / 11``; IVA 5 %: ``total / 21``; exento: 0.

    >>> liquidar_iva(110000)
    LiquidacionIVA(total=110000, gravado=100000, iva=10000, tasa=10)
    """
    divisores = {10: 11, 5: 21, 0: None}
    if tasa not in divisores:
        raise ValueError("La tasa debe ser 10, 5 o 0 (exento)")
    total_dec = Decimal(str(total)).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    if tasa == 0:
        return LiquidacionIVA(int(total_dec), int(total_dec), 0, 0)
    iva = (total_dec / divisores[tasa]).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return LiquidacionIVA(int(total_dec), int(total_dec - iva), int(iva), tasa)
