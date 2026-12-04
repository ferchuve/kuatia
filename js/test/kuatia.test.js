import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { test } from 'node:test';

import {
  cdc, digitoVerificador, esTimbradoValido, formatearGuaranies, formatearNumero,
  generarUrlQr, liquidarIva, montoEnLetras, numeroALetras, parsearNumero, ruc,
} from '../src/index.js';
import * as tablas from '../src/tablas.js';

const EJEMPLO = '01444444017001001001452822017012515873260988'; // Manual Técnico SIFEN

test('RUC del Manual Técnico', () => {
  assert.equal(ruc.calcularDv('44444401'), 7);
  assert.equal(ruc.formatear(44444401), '44444401-7');
  assert.ok(ruc.esValido(' 4.444.4401-7 '));
  assert.ok(!ruc.esValido('44444401-6'));
  for (const malo of ['', 'abc-', '123456789-1', 'sin guion']) assert.ok(!ruc.esValido(malo));
});

test('RUC con letra usa código ASCII y no distingue mayúsculas', () => {
  assert.equal(ruc.calcularDv('1234567A'), digitoVerificador('123456765'));
  assert.equal(ruc.calcularDv('1234567a'), ruc.calcularDv('1234567A'));
});

test('CDC: genera exactamente el ejemplo oficial', () => {
  const generado = cdc.generar({
    tipoDocumento: 1, ruc: '44444401-7', establecimiento: 1, puntoExpedicion: 1,
    numero: 14528, tipoContribuyente: 2, fechaEmision: '2017-01-25', codigoSeguridad: '587326098',
  });
  assert.equal(generado, EJEMPLO);
});

test('CDC: parsear', () => {
  const d = cdc.parsear(cdc.formatear(EJEMPLO));
  assert.equal(d.ruc, '44444401-7');
  assert.equal(d.numeroDocumento, '001-001-0014528');
  assert.equal(d.fechaEmision, '2017-01-25');
  assert.equal(d.descripcionTipo, 'Factura electrónica');
  assert.equal(d.codigoSeguridad, '587326098');
});

test('CDC: detecta errores', () => {
  assert.ok(!cdc.esValido(EJEMPLO.slice(0, 43)));
  assert.ok(!cdc.esValido(`${EJEMPLO.slice(0, 20)}9${EJEMPLO.slice(21)}`));
  assert.throws(() => cdc.generar({ tipoDocumento: 9, ruc: '44444401-7', establecimiento: 1, puntoExpedicion: 1, numero: 1, tipoContribuyente: 2, fechaEmision: '2026-12-04' }));
  assert.throws(() => cdc.generar({ tipoDocumento: 1, ruc: '44444401', establecimiento: 1, puntoExpedicion: 1, numero: 1, tipoContribuyente: 2, fechaEmision: '2026-12-04' }));
});

test('CDC: código de seguridad aleatorio y Date', () => {
  const c = cdc.generar({ tipoDocumento: 5, ruc: '44444401-7', establecimiento: 2, puntoExpedicion: 3, numero: 9, tipoContribuyente: 1, fechaEmision: new Date(2026, 11, 4) });
  assert.ok(cdc.esValido(c));
  assert.equal(cdc.parsear(c).fechaEmision, '2026-12-04');
  const codigos = new Set(Array.from({ length: 50 }, () => cdc.codigoSeguridad()));
  assert.ok(codigos.size > 45 && [...codigos].every((x) => /^\d{9}$/.test(x)));
});

test('QR: hash SHA-256 de parámetros + CSC, igual que en Python', async () => {
  const datos = {
    cdc: EJEMPLO, fechaEmision: '2017-01-25T10:11:00', total: 150000, totalIva: 13636,
    cantidadItems: 2, digestValue: 'dGVzdERpZ2VzdA==', idCsc: '0001',
    csc: 'ABCD0000000000000000000000000000', rucReceptor: '80012345',
  };
  const url = await generarUrlQr(datos);
  const [base, consulta] = url.split('?');
  assert.equal(`${base}?`, 'https://ekuatia.set.gov.py/consultas/qr?');
  const [sinHash, hash] = consulta.split('&cHashQR=');
  assert.equal(hash, createHash('sha256').update(sinHash + datos.csc).digest('hex'));
  const p = new URLSearchParams(consulta);
  assert.deepEqual([...p.keys()], ['nVersion', 'Id', 'dFeEmiDE', 'dRucRec', 'dTotGralOpe', 'dTotIVA', 'cItems', 'DigestValue', 'IdCSC', 'cHashQR']);
  assert.equal(Buffer.from(p.get('dFeEmiDE'), 'hex').toString(), datos.fechaEmision);
  const test2 = await generarUrlQr({ ...datos, rucReceptor: undefined, documentoReceptor: '1234567', ambiente: 'test' });
  assert.ok(test2.startsWith('https://ekuatia.set.gov.py/consultas-test/qr?') && test2.includes('dNumIDRec=1234567'));
});

test('números y montos en letras', () => {
  const casos = { 0: 'cero', 1: 'uno', 16: 'dieciséis', 21: 'veintiuno', 31: 'treinta y uno', 100: 'cien', 101: 'ciento uno', 1000: 'mil', 21000: 'veintiún mil', 101000: 'ciento un mil', 1000000: 'un millón', 2500000: 'dos millones quinientos mil', 1000000000: 'mil millones', 1000000000000: 'un billón', '-5': 'menos cinco' };
  for (const [n, t] of Object.entries(casos)) assert.equal(numeroALetras(Number(n)), t);
  assert.equal(montoEnLetras(1), 'UN GUARANÍ');
  assert.equal(montoEnLetras(1250000), 'UN MILLÓN DOSCIENTOS CINCUENTA MIL GUARANÍES');
  assert.equal(montoEnLetras(2000000), 'DOS MILLONES DE GUARANÍES');
  assert.equal(montoEnLetras(21000000), 'VEINTIÚN MILLONES DE GUARANÍES');
  assert.equal(montoEnLetras(5, { moneda: 'dólares', mayusculas: false }), 'cinco dólares');
});

test('guaraníes e IVA', () => {
  assert.equal(formatearGuaranies(1250000), 'Gs. 1.250.000');
  assert.equal(formatearGuaranies(-30000, '₲ '), '-₲ 30.000');
  assert.deepEqual(liquidarIva(110000), { total: 110000, gravado: 100000, iva: 10000, tasa: 10 });
  assert.deepEqual(liquidarIva(105000, 5), { total: 105000, gravado: 100000, iva: 5000, tasa: 5 });
  assert.equal(liquidarIva(50000, 0).iva, 0);
  assert.throws(() => liquidarIva(1000, 7));
});

test('comprobantes y timbrado', () => {
  assert.equal(formatearNumero(1, 1, 123), '001-001-0000123');
  assert.throws(() => parsearNumero('0-1-1'));
  assert.ok(esTimbradoValido('12345678'));
  assert.ok(!esTimbradoValido('02345678'));
});

test('tablas SIFEN', () => {
  assert.equal(tablas.departamentos.length, 18);
  const [villaElisa] = tablas.buscarCiudades('villa elisa');
  assert.equal(villaElisa.descripcion, 'VILLA ELISA');
  assert.equal(tablas.ubicacion(villaElisa.codigo).departamento.descripcion, 'CENTRAL');
  assert.ok(tablas.buscarCiudades('asunción').length > 0);
  assert.equal(tablas.unidadMedida(77).representacion, 'UNI');
  assert.equal(tablas.moneda('pyg').codigo, 'PYG');
  assert.throws(() => tablas.departamento(99));
  assert.ok(Object.isFrozen(tablas.departamentos[0]));
});
