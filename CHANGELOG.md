# Cambios

## 0.2.0 — 2026-12-04

- `tablas`: códigos del SIFEN (18 departamentos, 272 distritos, 6766 ciudades, unidades de medida, monedas, países y más), con búsqueda de ciudades sin tildes.
- Versión JavaScript en `js/` (npm), con tipos TypeScript.
- Probador web en GitHub Pages.
- Workflow para publicar en PyPI y npm al crear un Release.

## 0.1.0 — 2026-12-04

Primera versión:

- `ruc`: dígito verificador módulo 11, validación y formato (incluye RUC con letras).
- `cdc`: generación, validación y descomposición del CDC de 44 dígitos; código de seguridad aleatorio seguro.
- `qr`: URL del QR del KuDE con `cHashQR` (SHA-256), para producción y test.
- `montos`: número a letras, monto en letras, formato en guaraníes y liquidación de IVA 10 % / 5 %.
- `documento`: número de comprobante y validación de timbrado.
