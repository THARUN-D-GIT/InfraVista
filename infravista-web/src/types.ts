export type Json = Record<string, unknown>;

export interface StudyArea { id: string; name: string }

export type Category = 'facilities' | 'roads' | 'water' | 'other';

export interface Indicator { id: string; name: string; unit: string; category: Category }

export interface GridFeature {
  type: 'Feature';
  geometry: { type: string; coordinates: unknown };
  properties: Json;
}

export interface IndicatorPage { features: GridFeature[]; hasMore: boolean; raw: Json }
