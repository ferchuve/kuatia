export function digitoVerificador(valor: string | number, baseMax?: number): number;

export const ruc: {
  calcularDv(base: string | number): number;
  separar(valor: string): [string, number];
  esValido(valor: string): boolean;
  formatear(base: string | number): string;
};

export const TIPOS_DOCUMENTO: Record<number, string>;

export interface DatosCdc {
  tipoDocumento: number;
  descripcionTipo: string;
  rucEmisor: string;
  dvEmisor: number;
  ruc: string;
  establecimiento: string;
  puntoExpedicion: string;
  numero: string;
  numeroDocumento: string;
  tipoContribuyente: number;
  /** AAAA-MM-DD */
  fechaEmision: string;
  tipoEmision: number;
  codigoSeguridad: string;
  dv: number;
}

export interface OpcionesCdc {
  tipoDocumento: 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8;
  /** Con DV, ej. "80012345-0" */
  ruc: string;
  establecimiento: string | number;
  puntoExpedicion: string | number;
  numero: string | number;
  tipoContribuyente: 1 | 2;
  /** Date o "AAAA-MM-DD" */
  fechaEmision: Date | string;
  tipoEmision?: 1 | 2;
  codigoSeguridad?: string | number;
}

export const cdc: {
  codigoSeguridad(): string;
  generar(opciones: OpcionesCdc): string;
  parsear(valor: string): DatosCdc;
  esValido(valor: string): boolean;
  formatear(valor: string, separador?: string): string;
};

export const URL_QR_PRODUCCION: string;
export const URL_QR_TEST: string;

export interface OpcionesQr {
  cdc: string;
  fechaEmision: Date | string;
  total: number | string;
  totalIva: number | string;
  cantidadItems: number;
  digestValue: string;
  idCsc: string | number;
  csc: string;
  rucReceptor?: string;
  documentoReceptor?: string;
  version?: string | number;
  ambiente?: 'produccion' | 'test';
}
export function generarUrlQr(opciones: OpcionesQr): Promise<string>;

export function numeroALetras(numero: number, opciones?: { apocopar?: boolean }): string;
export function montoEnLetras(
  monto: number,
  opciones?: { moneda?: string; monedaSingular?: string; mayusculas?: boolean },
): string;
export function formatearGuaranies(monto: number, prefijo?: string): string;
export function liquidarIva(total: number, tasa?: 10 | 5 | 0): { total: number; gravado: number; iva: number; tasa: number };

export function formatearNumero(establecimiento: string | number, punto: string | number, numero: string | number): string;
export function parsearNumero(texto: string): { establecimiento: string; punto: string; numero: string; texto: string };
export function esTimbradoValido(timbrado: string | number): boolean;
