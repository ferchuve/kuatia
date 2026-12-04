export interface Fila {
  codigo: number | string;
  descripcion: string;
  [campo: string]: unknown;
}
export interface Ciudad extends Fila { codigo: number; distrito: number }
export interface Distrito extends Fila { codigo: number; departamento: number }

export const departamentos: readonly Fila[];
export const distritos: readonly Distrito[];
export const ciudades: readonly Ciudad[];
export const unidadesMedida: readonly Fila[];
export const monedas: readonly Fila[];
export const paises: readonly Fila[];
export const documentosIdentidad: readonly Fila[];
export const tiposPago: readonly Fila[];
export const tiposRegimen: readonly Fila[];
export const motivosNotaCredito: readonly Fila[];
export const motivosRemision: readonly Fila[];
export const tiposOperacion: readonly Fila[];

export function departamento(codigo: number): Fila;
export function distrito(codigo: number): Distrito;
export function ciudad(codigo: number): Ciudad;
export function unidadMedida(codigo: number): Fila;
export function moneda(codigo: string): Fila;
export function pais(codigo: string): Fila;
export function buscarCiudades(texto: string, opciones?: { departamento?: number }): Ciudad[];
export function ubicacion(codigoCiudad: number): { ciudad: Ciudad; distrito: Distrito; departamento: Fila };
