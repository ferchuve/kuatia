// Genera src/tablas.js a partir de las tablas JSON compartidas con la versión Python.
// Uso: npm run tablas
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const aqui = dirname(fileURLToPath(import.meta.url));
const origen = join(aqui, '..', '..', 'src', 'kuatia', 'datos');
const destino = join(aqui, '..', 'src', 'tablas.js');

const camel = (s) => s.replace(/_(\w)/g, (_, c) => c.toUpperCase());
let salida = `// Archivo generado por scripts/generar-tablas.mjs: no editar a mano.
// Datos de facturacionelectronicapy-xmlgen (MIT, © Marcos Silva / TIPS S.A.),
// tomados del Manual Técnico del SIFEN. Ver THIRD_PARTY_NOTICES.md.\n\n`;
const nombres = [];
for (const archivo of readdirSync(origen).filter((f) => f.endsWith('.json')).sort()) {
  const nombre = camel(archivo.replace('.json', ''));
  const datos = JSON.parse(readFileSync(join(origen, archivo), 'utf8'));
  salida += `export const ${nombre} = Object.freeze(${JSON.stringify(datos)}.map(Object.freeze));\n`;
  nombres.push(nombre);
}
salida += `
const indice = (filas) => new Map(filas.map((f) => [String(f.codigo).toUpperCase(), f]));
const indices = new Map();
function buscar(tabla, nombre, codigo) {
  if (!indices.has(nombre)) indices.set(nombre, indice(tabla));
  const fila = indices.get(nombre).get(String(codigo).trim().toUpperCase());
  if (!fila) throw new Error(\`Código \${codigo} no existe en \${nombre}\`);
  return fila;
}

export const departamento = (codigo) => buscar(departamentos, 'departamentos', codigo);
export const distrito = (codigo) => buscar(distritos, 'distritos', codigo);
export const ciudad = (codigo) => buscar(ciudades, 'ciudades', codigo);
export const unidadMedida = (codigo) => buscar(unidadesMedida, 'unidadesMedida', codigo);
export const moneda = (codigo) => buscar(monedas, 'monedas', codigo);
export const pais = (codigo) => buscar(paises, 'paises', codigo);

const normalizar = (t) => String(t).normalize('NFKD').replace(/[\\u0300-\\u036f]/g, '').toUpperCase().split(/\\s+/).filter(Boolean).join(' ');

/** Busca ciudades por nombre (sin importar tildes); primero las exactas. */
export function buscarCiudades(texto, { departamento: dep } = {}) {
  const q = normalizar(texto);
  if (!q) return [];
  const exactas = [];
  const parciales = [];
  for (const c of ciudades) {
    if (dep != null && distrito(c.distrito).departamento !== dep) continue;
    const n = normalizar(c.descripcion);
    if (n === q) exactas.push(c);
    else if (n.includes(q)) parciales.push(c);
  }
  return [...exactas, ...parciales];
}

/** Ciudad, distrito y departamento de un código de ciudad. */
export function ubicacion(codigoCiudad) {
  const c = ciudad(codigoCiudad);
  const d = distrito(c.distrito);
  return { ciudad: c, distrito: d, departamento: departamento(d.departamento) };
}
`;
writeFileSync(destino, salida);
console.log(`Generado ${destino} con: ${nombres.join(', ')}`);
