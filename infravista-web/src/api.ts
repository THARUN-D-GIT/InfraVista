import type { Category, GridFeature, Indicator, IndicatorPage, Json, StudyArea } from './types';
import { isObj, pick } from './cells';

const BASE = (import.meta.env.VITE_API_BASE as string | undefined) ?? 'http://127.0.0.1:8000';

const STATUS_TEXT: Record<number, string> = {
  400: 'Bad request (400): the API rejected the parameters.',
  404: 'Not found (404): unknown area or indicator.',
  422: 'Validation error (422): a parameter has the wrong type or range.',
  503: 'Service unavailable (503): backend data is not loaded yet.',
};

const AREA_NAMES: Record<string, string> = { hsr: 'HSR Layout', whitefield: 'Whitefield' };

export class ApiError extends Error {
  status: number;
  detail: string;
  constructor(status: number, message: string, detail = '') {
    super(detail ? `${message} ${detail}` : message);
    this.name = 'ApiError';
    this.status = status;
    this.detail = detail;
  }
}

export const errMsg = (e: unknown) => (e instanceof Error ? e.message : String(e));

async function request(path: string, params: Record<string, string | number | undefined> = {}): Promise<unknown> {
  const url = new URL(BASE + path);
  for (const [k, v] of Object.entries(params)) if (v !== undefined) url.searchParams.set(k, String(v));
  let res: Response;
  try {
    res = await fetch(url);
  } catch {
    throw new ApiError(0, `Cannot reach the API at ${BASE}. Is Uvicorn running (and CORS allowing this origin)?`);
  }
  if (!res.ok) {
    let detail = '';
    try {
      const b: unknown = await res.json();
      const d = isObj(b) ? (b.detail ?? b) : b;
      detail = typeof d === 'string' ? d : JSON.stringify(d);
    } catch { /* ignore */ }
    throw new ApiError(res.status, STATUS_TEXT[res.status] ?? `Request failed (${res.status}).`, detail);
  }
  return res.json();
}

function asObjects(x: unknown, keys: string[]): unknown[] {
  if (Array.isArray(x)) return x;
  if (isObj(x)) for (const k of [...keys, 'indicator_ids', 'study_areas']) if (Array.isArray(x[k])) return x[k] as unknown[];
  return [];
}

function categorize(id: string, name: string, cat: string): Category {
  const c = cat.toLowerCase();
  if (c === 'facilities' || c === 'roads' || c === 'water') return c;
  const t = `${c} ${id} ${name}`.toLowerCase();
  if (/^facility|facilit|school|hospital|clinic|college|transit/.test(t)) return 'facilities';
  if (/road|street|intersection|connectivity/.test(t)) return 'roads';
  if (/water|drain|sewer|flood|lake|tank|supply|sanit|stream|river|ditch|weir|lock_gate/.test(t)) return 'water';
  return 'other';
}

function toIndicator(x: unknown): Indicator | null {
  if (typeof x === 'string') {
    const unit = x.includes('km_per_km2') ? 'km/km²' : x.includes('share') ? 'share' : x.startsWith('facility_count') ? 'count' : '';
    const name = x.replace(/_/g, ' ').replace(/^./, (c) => c.toUpperCase());
    return { id: x, name, unit, category: categorize(x, x, '') };
  }
  if (!isObj(x)) return null;
  const id = String(pick(x, ['indicator_id', 'id', 'slug']) ?? '');
  if (!id) return null;
  const name = String(pick(x, ['name', 'label', 'title', 'indicator_name']) ?? id);
  const unit = String(pick(x, ['unit', 'units']) ?? '');
  const cat = String(pick(x, ['category', 'group', 'domain', 'sector', 'theme']) ?? '');
  return { id, name, unit, category: categorize(id, name, cat) };
}

// ---- 7 endpoints -----------------------------------------------------------

export const getHealth = () => request('/health');

export async function getStudyAreas(): Promise<StudyArea[]> {
  const raw = await request('/study-areas');
  return asObjects(raw, ['study_areas', 'areas', 'items', 'data']).flatMap((x) => {
    if (typeof x === 'string') return [{ id: x, name: AREA_NAMES[x] ?? x }];
    if (!isObj(x)) return [];
    const id = String(pick(x, ['zone_id', 'area_id', 'id', 'slug']) ?? '');
    return id ? [{ id, name: String(pick(x, ['name', 'label', 'title']) ?? AREA_NAMES[id] ?? id) }] : [];
  });
}

export async function getIndicators(): Promise<Indicator[]> {
  const raw = await request('/indicators');
  return asObjects(raw, ['indicators', 'items', 'data']).map(toIndicator).filter((x): x is Indicator => !!x);
}

export async function getAreaIndicators(areaId: string): Promise<Indicator[]> {
  const raw = await request(`/indicators/${encodeURIComponent(areaId)}`);
  return asObjects(raw, ['indicators', 'items', 'data']).map(toIndicator).filter((x): x is Indicator => !!x);
}

export async function getIndicatorPage(
  areaId: string, indicatorId: string,
  opts: { dataset?: 'grid' | 'window'; offset?: number; limit?: number } = {},
): Promise<IndicatorPage> {
  const raw = await request(`/indicators/${encodeURIComponent(areaId)}/${encodeURIComponent(indicatorId)}`, {
    dataset: opts.dataset ?? 'grid',
    offset: opts.offset ?? 0,
    limit: Math.min(opts.limit ?? 500, 500),
  });
  const root: Json = isObj(raw) ? raw : {};
  const holder = ['features', 'data', 'grid', 'result'].map((k) => root[k]).find((v) => isObj(v) && Array.isArray(v.features));
  const features = (Array.isArray(root.features) ? root.features
    : isObj(holder) ? holder.features : []) as GridFeature[];
  const pg = isObj(root.pagination) ? root.pagination : {};
  const hasMore = Boolean(root.has_more ?? pg.has_more ?? false);
  return { features, hasMore, raw: root };
}

/** Loops while has_more is true (limit 500 per page, capped at 50 pages as a safety net). */
export async function getAllGridFeatures(areaId: string, indicatorId: string): Promise<GridFeature[]> {
  const all: GridFeature[] = [];
  let offset = 0;
  for (let i = 0; i < 50; i++) {
    const page = await getIndicatorPage(areaId, indicatorId, { dataset: 'grid', offset, limit: 500 });
    all.push(...page.features);
    if (!page.hasMore || page.features.length === 0) break;
    offset += page.features.length;
  }
  return all;
}

export const getReadiness = (areaId?: string) => request('/reports/demand-readiness', { area_id: areaId });
export const getRecommendations = (areaId?: string) => request('/reports/planning-recommendations', { area_id: areaId });