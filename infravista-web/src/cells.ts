import type { Json } from './types';

export const pretty = (k: string) => k.replace(/_/g, ' ').replace(/^./, (c) => c.toUpperCase());

export const isObj = (v: unknown): v is Json =>
  typeof v === 'object' && v !== null && !Array.isArray(v);

export function pick(o: Json, keys: string[]): unknown {
  for (const k of keys) if (o[k] !== undefined && o[k] !== null) return o[k];
  return undefined;
}

/** quality_flags is a ";"-separated string in grid features and an array in reports. */
export function toList(v: unknown): string[] {
  if (Array.isArray(v)) return v.map(String).filter(Boolean);
  if (typeof v === 'string') return v.split(';').map((s) => s.trim()).filter(Boolean);
  return [];
}

export function getValue(p: Json): number | null {
  const v = p.value;
  return typeof v === 'number' && Number.isFinite(v) ? v : null;
}

/** Grey = no value, zero, or small denominator (zero is NOT the same as absent). */
export function isGrey(p: Json): boolean {
  const v = getValue(p);
  if (v === null || v === 0) return true;
  const flags = toList(p.quality_flags).join(' ').toLowerCase();
  return flags.includes('small_denominator') || flags.includes('zero');
}

export const RAMP = ['#fef0d9', '#fdcc8a', '#fc8d59', '#e34a33', '#b30000'];
export const GREY = '#c4c4c4';

export function colorFor(v: number, min: number, max: number): string {
  if (max <= min) return RAMP[2];
  const t = (v - min) / (max - min);
  return RAMP[Math.min(RAMP.length - 1, Math.max(0, Math.floor(t * RAMP.length)))];
}
