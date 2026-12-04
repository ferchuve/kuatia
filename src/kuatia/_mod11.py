"""Algoritmo módulo 11 usado por la SET/DNIT para RUC y CDC."""

from __future__ import annotations


def _a_digitos(valor: str) -> str:
    """Reemplaza cada carácter no numérico por su código ASCII.

    Así lo define el algoritmo oficial para RUC que contienen letras
    (por ejemplo, cédulas de extranjeros terminadas en letra).
    """
    salida = []
    for caracter in valor.upper():
        if caracter.isdigit():
            salida.append(caracter)
        else:
            salida.append(str(ord(caracter)))
    return "".join(salida)


def digito_verificador(valor: str, base_max: int = 11) -> int:
    """Calcula el dígito verificador módulo 11.

    Se multiplica cada dígito, de derecha a izquierda, por los pesos
    2, 3, ... ``base_max`` (y se reinicia en 2). Si el resto de la suma
    entre 11 es mayor a 1, el dígito es ``11 - resto``; si no, es 0.
    """
    if not valor:
        raise ValueError("El valor no puede estar vacío")
    numeros = _a_digitos(str(valor).strip())
    total = 0
    peso = 2
    for caracter in reversed(numeros):
        if peso > base_max:
            peso = 2
        total += int(caracter) * peso
        peso += 1
    resto = total % 11
    return 11 - resto if resto > 1 else 0
