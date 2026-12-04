# kuatia

**Utilidades para la facturación electrónica de Paraguay (SIFEN / e-Kuatia), en Python y JavaScript.**

[![tests](https://github.com/ferchuve/kuatia/actions/workflows/tests.yml/badge.svg)](https://github.com/ferchuve/kuatia/actions/workflows/tests.yml)

**[Probalo en el navegador →](https://ferchuve.github.io/kuatia/)**

*Kuatia* significa "papel" o "documento" en guaraní.

`kuatia` resuelve las partes pequeñas pero tediosas de facturar electrónicamente en Paraguay. No tiene dependencias, está tipada y cada algoritmo se prueba contra los ejemplos del Manual Técnico del SIFEN.

| Módulo | Para qué sirve |
|---|---|
| `kuatia.ruc` | Calcular y validar el dígito verificador del RUC (incluye RUC con letras) |
| `kuatia.cdc` | Generar, validar y descomponer el CDC de 44 dígitos |
| `kuatia.qr` | Armar la URL del código QR del KuDE, con su `cHashQR` |
| `kuatia.montos` | Montos en letras ("UN MILLÓN DE GUARANÍES"), formato `Gs. 1.250.000` y liquidación de IVA 10 % / 5 % |
| `kuatia.documento` | Números de comprobante `001-001-0000123` y timbrados |
| `kuatia.tablas` | Tablas de códigos del SIFEN: departamentos, distritos, ciudades, unidades de medida, monedas, países y más |

> Proyecto comunitario. **No es oficial ni está afiliado a la DNIT/SET.** Verificá siempre tus documentos con el ambiente de pruebas del SIFEN.

## Instalación

```bash
pip install kuatia      # Python
npm install kuatia      # JavaScript / Node.js (ver js/README.md)
```

Requiere Python 3.10 o superior.

## Uso

### RUC

```python
from kuatia import ruc

ruc.calcular_dv("44444401")      # 7
ruc.formatear("44444401")        # "44444401-7"
ruc.es_valido("44444401-7")      # True
ruc.es_valido("4.444.4401-6")    # False
```

### CDC (Código de Control)

```python
from kuatia import cdc

codigo = cdc.generar(
    tipo_documento=1,            # 1 = factura electrónica
    ruc="44444401-7",
    establecimiento=1,
    punto_expedicion=1,
    numero=14528,
    tipo_contribuyente=2,        # 1 = física, 2 = jurídica
    fecha_emision="2017-01-25",
    codigo_seguridad="587326098" # si lo omitís, se genera uno seguro al azar
)
# "01444444017001001001452822017012515873260988"

cdc.es_valido("0144 4444 0170 0100 1001 4528 2201 7012 5158 7326 0988")  # True

datos = cdc.parsear(codigo)
datos.ruc                # "44444401-7"
datos.numero_documento   # "001-001-0014528"
datos.fecha_emision      # datetime.date(2017, 1, 25)
datos.descripcion_tipo   # "Factura electrónica"

cdc.formatear(codigo)    # "0144 4444 0170 0100 ..." (como se imprime en el KuDE)
```

### QR del KuDE

```python
from kuatia import qr

url = qr.generar_url(
    cdc=codigo,
    fecha_emision="2017-01-25T10:11:00",   # dFeEmiDE
    ruc_receptor="80012345",                # o documento_receptor="1234567"
    total=150000,                           # dTotGralOpe
    total_iva=13636,                        # dTotIVA
    cantidad_items=2,
    digest_value="...",                     # DigestValue de la firma del XML
    id_csc="0001",
    csc="TU-CSC-SECRETO",
    ambiente="test",                        # o "produccion"
)
```

### Montos e IVA

```python
from kuatia import monto_en_letras, formatear_guaranies, liquidar_iva

monto_en_letras(1_250_000)   # "UN MILLÓN DOSCIENTOS CINCUENTA MIL GUARANÍES"
monto_en_letras(2_000_000)   # "DOS MILLONES DE GUARANÍES"
formatear_guaranies(1250000) # "Gs. 1.250.000"

liquidar_iva(110000)         # LiquidacionIVA(total=110000, gravado=100000, iva=10000, tasa=10)
liquidar_iva(105000, tasa=5) # LiquidacionIVA(total=105000, gravado=100000, iva=5000, tasa=5)
```

### Tablas de códigos del SIFEN

```python
from kuatia import tablas

ciudad = tablas.buscar_ciudades("villa elisa")[0]   # sin importar tildes
tablas.ubicacion(ciudad["codigo"])
# {'ciudad': {...VILLA ELISA}, 'distrito': {...VILLA ELISA}, 'departamento': {...CENTRAL}}

tablas.unidad_medida(77)   # {'codigo': 77, 'representacion': 'UNI', 'descripcion': 'Unidad'}
tablas.moneda("PYG")       # {'codigo': 'PYG', 'descripcion': 'Guarani'}
tablas.tabla("motivos_nota_credito")
```

### Comprobantes y timbrado

```python
from kuatia import documento

documento.formatear_numero(1, 1, 123)                 # "001-001-0000123"
documento.parsear_numero("001-001-0000123").siguiente()  # 001-001-0000124
documento.es_timbrado_valido("12345678")              # True
```

## ¿Y la firma, el XML y el envío al SIFEN?

`kuatia` no arma ni firma el XML, ni lo envía a los servicios web. Para eso hay proyectos completos, como [`sifen`](https://pypi.org/project/sifen/) (Python) y [facturacionelectronicapy](https://github.com/TIPS-SA) (Node.js). `kuatia` funciona junto a ellos: calcula el CDC antes de armar el XML, arma el QR después de firmarlo y escribe el monto en letras del KuDE.

## Otros proyectos

- [Tape](https://github.com/ferchuve/tape): control de flota y rutas de recolección optimizadas para logística en Paraguay (npm: `tape-rutas`). [Usalo en el navegador →](https://ferchuve.github.io/tape/)

## Contribuir

¡Toda ayuda suma! Mirá [CONTRIBUTING.md](CONTRIBUTING.md). Algunas ideas abiertas:

- Validación de cédula de identidad y RUC de extranjeros
- Generación del KuDE en PDF
- Validaciones de los tipos de documento según la versión vigente del Manual Técnico

## Estructura del repositorio

- `src/kuatia/`: librería Python
- `js/`: librería JavaScript (mismo comportamiento y tests equivalentes)
- `docs/`: probador web publicado en GitHub Pages

## Licencia

[MIT](LICENSE). Las tablas de códigos provienen de facturacionelectronicapy-xmlgen (MIT); ver [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
