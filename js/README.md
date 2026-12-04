# kuatia (JavaScript)

**Utilidades para la facturación electrónica de Paraguay (SIFEN / e-Kuatia), para Node.js y navegadores.**

Es la misma librería que la versión Python, con los mismos algoritmos y tests. No tiene dependencias, trae tipos de TypeScript y funciona con Node.js 20+ y navegadores modernos.

> Proyecto comunitario. **No es oficial ni está afiliado a la DNIT/SET.**

## Instalación

```bash
npm install kuatia
```

## Uso

```js
import { ruc, cdc, generarUrlQr, montoEnLetras, formatearGuaranies, liquidarIva } from 'kuatia';

ruc.formatear('44444401');        // "44444401-7"
ruc.esValido('44444401-7');       // true

const codigo = cdc.generar({
  tipoDocumento: 1, ruc: '44444401-7', establecimiento: 1, puntoExpedicion: 1,
  numero: 14528, tipoContribuyente: 2, fechaEmision: '2017-01-25',
  codigoSeguridad: '587326098',   // opcional: si falta, se genera uno seguro
});                               // "01444444017001001001452822017012515873260988"

cdc.parsear(codigo).numeroDocumento;  // "001-001-0014528"
cdc.formatear(codigo);                // "0144 4444 0170 ..."

montoEnLetras(2000000);           // "DOS MILLONES DE GUARANÍES"
formatearGuaranies(1250000);      // "Gs. 1.250.000"
liquidarIva(110000);              // { total: 110000, gravado: 100000, iva: 10000, tasa: 10 }

const url = await generarUrlQr({
  cdc: codigo, fechaEmision: '2017-01-25T10:11:00', rucReceptor: '80012345',
  total: 150000, totalIva: 13636, cantidadItems: 2,
  digestValue: '...', idCsc: '0001', csc: 'TU-CSC', ambiente: 'test',
});
```

### Tablas de códigos del SIFEN

Se importan aparte para no cargar sus ~450 KB si no las usás:

```js
import { buscarCiudades, ubicacion, unidadMedida, moneda } from 'kuatia/tablas';

const [ciudad] = buscarCiudades('villa elisa');  // sin importar tildes
ubicacion(ciudad.codigo);  // { ciudad, distrito: VILLA ELISA, departamento: CENTRAL }
unidadMedida(77);          // { codigo: 77, representacion: "UNI", descripcion: "Unidad" }
```

Incluye departamentos, distritos, ciudades, unidades de medida, monedas, países, tipos de documento de identidad, tipos de pago, tipos de régimen, motivos de nota de crédito y de remisión, y tipos de operación.

## Licencia

MIT. Las tablas provienen de facturacionelectronicapy-xmlgen (MIT); ver [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
