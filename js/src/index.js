/**
 * kuatia — utilidades para la facturación electrónica de Paraguay (SIFEN).
 * Versión JavaScript (Node.js 20+ y navegadores modernos). Sin dependencias.
 * Proyecto comunitario, no oficial ni afiliado a la DNIT.
 */

// ───────────────────────── Módulo 11 ─────────────────────────

/** Dígito verificador módulo 11 (RUC y CDC). Las letras se reemplazan por su código ASCII. */
export function digitoVerificador(valor, baseMax = 11) {
  const texto = String(valor ?? '').trim().toUpperCase();
  if (!texto) throw new Error('El valor no puede estar vacío');
  let numeros = '';
  for (const c of texto) numeros += c >= '0' && c <= '9' ? c : String(c.charCodeAt(0));
  let total = 0;
  let peso = 2;
  for (let i = numeros.length - 1; i >= 0; i--) {
    if (peso > baseMax) peso = 2;
    total += Number(numeros[i]) * peso;
    peso++;
  }
  const resto = total % 11;
  return resto > 1 ? 11 - resto : 0;
}

// ───────────────────────── RUC ─────────────────────────

const PATRON_RUC = /^[0-9A-Z]{1,8}$/;
const limpiarRuc = (ruc) => String(ruc).replace(/[\s.]/g, '').toUpperCase();

export const ruc = {
  /** `calcularDv("44444401")` → 7 */
  calcularDv(base) {
    const b = limpiarRuc(base);
    if (!PATRON_RUC.test(b)) throw new Error(`RUC base inválido: ${base}`);
    return digitoVerificador(b);
  },
  /** `separar("80012345-0")` → `["80012345", 0]` */
  separar(valor) {
    const limpio = limpiarRuc(valor);
    const i = limpio.lastIndexOf('-');
    if (i < 0) throw new Error(`El RUC debe incluir el dígito verificador: ${valor}`);
    const base = limpio.slice(0, i);
    const dv = limpio.slice(i + 1);
    if (!PATRON_RUC.test(base) || !/^\d$/.test(dv)) throw new Error(`Formato de RUC inválido: ${valor}`);
    return [base, Number(dv)];
  },
  /** `esValido("44444401-7")` → true */
  esValido(valor) {
    try {
      const [base, dv] = ruc.separar(valor);
      return digitoVerificador(base) === dv;
    } catch {
      return false;
    }
  },
  /** `formatear("44444401")` → "44444401-7" */
  formatear(base) {
    const b = limpiarRuc(base);
    return `${b}-${ruc.calcularDv(b)}`;
  },
};

// ───────────────────────── CDC ─────────────────────────

export const TIPOS_DOCUMENTO = {
  1: 'Factura electrónica',
  2: 'Factura electrónica de exportación',
  3: 'Factura electrónica de importación',
  4: 'Autofactura electrónica',
  5: 'Nota de crédito electrónica',
  6: 'Nota de débito electrónica',
  7: 'Nota de remisión electrónica',
  8: 'Comprobante de retención electrónico',
};

const soloDigitos = (valor, largo, campo) => {
  const t = String(valor).trim();
  if (!/^\d+$/.test(t)) throw new Error(`${campo} debe ser numérico: ${valor}`);
  if (t.length > largo) throw new Error(`${campo} admite hasta ${largo} dígitos: ${valor}`);
  return t.padStart(largo, '0');
};

const fechaAAAAMMDD = (fecha) => {
  if (fecha instanceof Date) {
    if (Number.isNaN(fecha.getTime())) throw new Error('Fecha inválida');
    const p = (n) => String(n).padStart(2, '0');
    return `${fecha.getFullYear()}${p(fecha.getMonth() + 1)}${p(fecha.getDate())}`;
  }
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(fecha));
  if (!m) throw new Error(`Fecha inválida: ${fecha}`);
  return m[1] + m[2] + m[3];
};

const randomInt = (max) => {
  const a = new Uint32Array(1);
  globalThis.crypto.getRandomValues(a);
  return a[0] % max;
};

const limpiarCdc = (c) => String(c).replace(/[\s.-]/g, '');

export const cdc = {
  /** Código de seguridad aleatorio de 9 dígitos (crypto.getRandomValues). */
  codigoSeguridad() {
    return String(randomInt(999_999_999) + 1).padStart(9, '0');
  },

  /** Genera un CDC de 44 dígitos. `ruc` debe incluir el DV. */
  generar({
    tipoDocumento, ruc: rucEmisor, establecimiento, puntoExpedicion, numero,
    tipoContribuyente, fechaEmision, tipoEmision = 1, codigoSeguridad,
  }) {
    if (!TIPOS_DOCUMENTO[tipoDocumento]) throw new Error(`Tipo de documento desconocido: ${tipoDocumento}`);
    if (![1, 2].includes(tipoContribuyente)) throw new Error('tipoContribuyente debe ser 1 (física) o 2 (jurídica)');
    if (![1, 2].includes(tipoEmision)) throw new Error('tipoEmision debe ser 1 (normal) o 2 (contingencia)');
    const [base, dv] = ruc.separar(rucEmisor);
    const cuerpo =
      String(tipoDocumento).padStart(2, '0') +
      base.padStart(8, '0') +
      dv +
      soloDigitos(establecimiento, 3, 'establecimiento') +
      soloDigitos(puntoExpedicion, 3, 'puntoExpedicion') +
      soloDigitos(numero, 7, 'numero') +
      tipoContribuyente +
      fechaAAAAMMDD(fechaEmision) +
      tipoEmision +
      soloDigitos(codigoSeguridad ?? cdc.codigoSeguridad(), 9, 'codigoSeguridad');
    return cuerpo + digitoVerificador(cuerpo);
  },

  /** Descompone un CDC. Lanza Error si es inválido. Acepta espacios o guiones. */
  parsear(valor) {
    const c = limpiarCdc(valor);
    if (!/^\d{44}$/.test(c)) throw new Error('El CDC debe tener exactamente 44 dígitos');
    const dv = digitoVerificador(c.slice(0, 43));
    if (dv !== Number(c[43])) throw new Error(`Dígito verificador incorrecto: es ${c[43]}, debería ser ${dv}`);
    const f = c.slice(25, 33);
    const d = new Date(Date.UTC(+f.slice(0, 4), +f.slice(4, 6) - 1, +f.slice(6, 8)));
    if (d.getUTCMonth() + 1 !== +f.slice(4, 6) || d.getUTCDate() !== +f.slice(6, 8)) {
      throw new Error(`Fecha de emisión inválida en el CDC: ${f}`);
    }
    const rucEmisor = c.slice(2, 10);
    return {
      tipoDocumento: Number(c.slice(0, 2)),
      descripcionTipo: TIPOS_DOCUMENTO[Number(c.slice(0, 2))] ?? 'Desconocido',
      rucEmisor,
      dvEmisor: Number(c[10]),
      ruc: `${rucEmisor.replace(/^0+/, '') || '0'}-${c[10]}`,
      establecimiento: c.slice(11, 14),
      puntoExpedicion: c.slice(14, 17),
      numero: c.slice(17, 24),
      numeroDocumento: `${c.slice(11, 14)}-${c.slice(14, 17)}-${c.slice(17, 24)}`,
      tipoContribuyente: Number(c[24]),
      fechaEmision: `${f.slice(0, 4)}-${f.slice(4, 6)}-${f.slice(6, 8)}`,
      tipoEmision: Number(c[33]),
      codigoSeguridad: c.slice(34, 43),
      dv: Number(c[43]),
    };
  },

  esValido(valor) {
    try {
      cdc.parsear(valor);
      return true;
    } catch {
      return false;
    }
  },

  /** Agrupa de a 4 dígitos, como en el KuDE. */
  formatear(valor, separador = ' ') {
    return (limpiarCdc(valor).match(/.{1,4}/g) ?? []).join(separador);
  },
};

// ───────────────────────── QR del KuDE ─────────────────────────

export const URL_QR_PRODUCCION = 'https://ekuatia.set.gov.py/consultas/qr?';
export const URL_QR_TEST = 'https://ekuatia.set.gov.py/consultas-test/qr?';

const hex = (texto) => Array.from(new TextEncoder().encode(texto), (b) => b.toString(16).padStart(2, '0')).join('');

async function sha256Hex(texto) {
  const buf = await globalThis.crypto.subtle.digest('SHA-256', new TextEncoder().encode(texto));
  return Array.from(new Uint8Array(buf), (b) => b.toString(16).padStart(2, '0')).join('');
}

const fechaQr = (f) => {
  if (!(f instanceof Date)) return String(f);
  const p = (n) => String(n).padStart(2, '0');
  return `${f.getFullYear()}-${p(f.getMonth() + 1)}-${p(f.getDate())}T${p(f.getHours())}:${p(f.getMinutes())}:${p(f.getSeconds())}`;
};

const montoQr = (v) => (typeof v === 'string' ? v : String(Number(v)));

/** Arma la URL del QR del KuDE (asíncrona: usa Web Crypto para el SHA-256). */
export async function generarUrlQr({
  cdc: id, fechaEmision, total, totalIva, cantidadItems, digestValue, idCsc, csc,
  rucReceptor, documentoReceptor, version = 150, ambiente = 'produccion',
}) {
  if ((rucReceptor == null) === (documentoReceptor == null)) throw new Error('Indicá rucReceptor o documentoReceptor (solo uno)');
  if (!['produccion', 'test'].includes(ambiente)) throw new Error("ambiente debe ser 'produccion' o 'test'");
  if (!csc) throw new Error('Falta el CSC');
  const partes = [
    `nVersion=${version}`,
    `Id=${id}`,
    `dFeEmiDE=${hex(fechaQr(fechaEmision))}`,
    rucReceptor != null ? `dRucRec=${rucReceptor}` : `dNumIDRec=${documentoReceptor}`,
    `dTotGralOpe=${montoQr(total)}`,
    `dTotIVA=${montoQr(totalIva)}`,
    `cItems=${Math.trunc(Number(cantidadItems))}`,
    `DigestValue=${hex(digestValue)}`,
    `IdCSC=${String(idCsc).padStart(4, '0')}`,
  ];
  const cadena = partes.join('&');
  const hash = await sha256Hex(cadena + csc);
  return `${ambiente === 'produccion' ? URL_QR_PRODUCCION : URL_QR_TEST}${cadena}&cHashQR=${hash}`;
}

// ───────────────────────── Montos ─────────────────────────

const UNIDADES = ['cero', 'uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce', 'trece', 'catorce', 'quince', 'dieciséis', 'diecisiete', 'dieciocho', 'diecinueve', 'veinte', 'veintiuno', 'veintidós', 'veintitrés', 'veinticuatro', 'veinticinco', 'veintiséis', 'veintisiete', 'veintiocho', 'veintinueve'];
const DECENAS = { 3: 'treinta', 4: 'cuarenta', 5: 'cincuenta', 6: 'sesenta', 7: 'setenta', 8: 'ochenta', 9: 'noventa' };
const CENTENAS = { 1: 'ciento', 2: 'doscientos', 3: 'trescientos', 4: 'cuatrocientos', 5: 'quinientos', 6: 'seiscientos', 7: 'setecientos', 8: 'ochocientos', 9: 'novecientos' };

function menorAMil(n, apocopar) {
  if (n === 100) return 'cien';
  const p = [];
  const c = Math.floor(n / 100);
  const r = n % 100;
  if (c) p.push(CENTENAS[c]);
  if (r) {
    let t = r < 30 ? UNIDADES[r] : DECENAS[Math.floor(r / 10)] + (r % 10 ? ` y ${UNIDADES[r % 10]}` : '');
    if (apocopar) {
      if (t.endsWith('veintiuno')) t = `${t.slice(0, -9)}veintiún`;
      else if (t.endsWith('uno')) t = t.slice(0, -1);
    }
    p.push(t);
  }
  return p.join(' ');
}

function menorAMillon(n, apocopar) {
  const m = Math.floor(n / 1000);
  const r = n % 1000;
  const p = [];
  if (m === 1) p.push('mil');
  else if (m > 1) p.push(`${menorAMil(m, true)} mil`);
  if (r) p.push(menorAMil(r, apocopar));
  return p.join(' ');
}

const redondear = (v) => Math.round(Number(v));

/** Escribe un entero en letras: `numeroALetras(21)` → "veintiuno". */
export function numeroALetras(numero, { apocopar = false } = {}) {
  const n = Math.trunc(Number(numero));
  if (!Number.isSafeInteger(n)) throw new Error('Número inválido o demasiado grande');
  if (n < 0) return `menos ${numeroALetras(-n, { apocopar })}`;
  if (n === 0) return 'cero';
  const p = [];
  let r = n;
  for (const [valor, singular, plural] of [[1e12, 'billón', 'billones'], [1e6, 'millón', 'millones']]) {
    const q = Math.floor(r / valor);
    r %= valor;
    if (q === 1) p.push(`un ${singular}`);
    else if (q > 1) p.push(`${menorAMillon(q, true)} ${plural}`);
  }
  if (r) p.push(menorAMillon(r, apocopar));
  return p.join(' ');
}

/** `montoEnLetras(2000000)` → "DOS MILLONES DE GUARANÍES" */
export function montoEnLetras(monto, { moneda = 'guaraníes', monedaSingular = 'guaraní', mayusculas = true } = {}) {
  const n = redondear(monto);
  let t = numeroALetras(n, { apocopar: true });
  if (n !== 0 && n % 1e6 === 0) t += ' de';
  t = `${t} ${Math.abs(n) === 1 ? monedaSingular : moneda}`;
  return mayusculas ? t.toUpperCase() : t;
}

/** `formatearGuaranies(1250000)` → "Gs. 1.250.000" */
export function formatearGuaranies(monto, prefijo = 'Gs. ') {
  const n = redondear(monto);
  const miles = String(Math.abs(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  return `${n < 0 ? '-' : ''}${prefijo}${miles}`;
}

/** Separa el IVA incluido: 10 % → total/11, 5 % → total/21, 0 → exento. */
export function liquidarIva(total, tasa = 10) {
  const divisores = { 10: 11, 5: 21, 0: null };
  if (!(tasa in divisores)) throw new Error('La tasa debe ser 10, 5 o 0 (exento)');
  const t = redondear(total);
  const iva = tasa === 0 ? 0 : Math.round(t / divisores[tasa]);
  return { total: t, gravado: t - iva, iva, tasa };
}

// ───────────────────────── Comprobantes ─────────────────────────

/** `formatearNumero(1, 1, 123)` → "001-001-0000123" */
export function formatearNumero(establecimiento, punto, numero) {
  return parsearNumero(`${establecimiento}-${punto}-${numero}`).texto;
}

export function parsearNumero(texto) {
  const m = /^\s*(\d{1,3})\s*-\s*(\d{1,3})\s*-\s*(\d{1,7})\s*$/.exec(String(texto));
  if (!m) throw new Error(`Número de comprobante inválido: ${texto}`);
  if (m.slice(1).some((x) => Number(x) === 0)) throw new Error('Establecimiento, punto y número deben ser mayores a cero');
  const [establecimiento, punto, numero] = [m[1].padStart(3, '0'), m[2].padStart(3, '0'), m[3].padStart(7, '0')];
  return { establecimiento, punto, numero, texto: `${establecimiento}-${punto}-${numero}` };
}

export function esTimbradoValido(timbrado) {
  return /^[1-9]\d{7}$/.test(String(timbrado).trim());
}
