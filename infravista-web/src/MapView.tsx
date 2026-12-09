import { useEffect, useMemo } from 'react';
import { MapContainer, TileLayer, GeoJSON, useMap } from 'react-leaflet';
import L from 'leaflet';
import type { PathOptions } from 'leaflet';
import type { GeoJsonObject } from 'geojson';
import 'leaflet/dist/leaflet.css';
import type { GridFeature, Json } from './types';
import { GREY, RAMP, colorFor, getValue, isGrey } from './cells';

function FitBounds({ data }: { data: GeoJsonObject }) {
  const map = useMap();
  useEffect(() => {
    const b = L.geoJSON(data).getBounds();
    if (b.isValid()) map.fitBounds(b, { padding: [20, 20] });
  }, [data, map]);
  return null;
}

interface Props {
  features: GridFeature[];
  selected: number | null;
  onSelect: (i: number) => void;
  unit: string;
}

export default function MapView({ features, selected, onSelect, unit }: Props) {
  const data = useMemo(() => ({
    type: 'FeatureCollection',
    features: features.map((f, i) => ({ ...f, properties: { ...f.properties, __idx: i } })),
  }) as unknown as GeoJsonObject, [features]);

  const { min, max } = useMemo(() => {
    const vals = features.map((f) => (isGrey(f.properties) ? null : getValue(f.properties))).filter((v): v is number => v !== null);
    return vals.length ? { min: Math.min(...vals), max: Math.max(...vals) } : { min: 0, max: 0 };
  }, [features]);

  const style = (f?: { properties?: Json | null }): PathOptions => {
    const p = f?.properties ?? {};
    const sel = p.__idx === selected;
    const v = getValue(p);
    const fill = isGrey(p) || v === null ? GREY : colorFor(v, min, max);
    return { fillColor: fill, fillOpacity: 0.8, color: sel ? '#000' : '#666', weight: sel ? 3 : 0.5 };
  };

  const step = (max - min) / RAMP.length;
  const fmt = (n: number) => (Math.abs(n) >= 100 ? n.toFixed(0) : n.toFixed(2));

  return (
    <div className="map-wrap">
      <MapContainer center={[12.97, 77.64]} zoom={13} style={{ height: '100%', width: '100%' }}>
        <TileLayer attribution="&copy; OpenStreetMap contributors" url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" />
        {features.length > 0 && (
          <>
            <GeoJSON
              key={`${features.length}-${selected}-${min}-${max}`}
              data={data}
              style={style}
              onEachFeature={(f, layer) => {
                layer.on('click', () => onSelect(Number((f.properties as Json).__idx)));
              }}
            />
            <FitBounds data={data} />
          </>
        )}
      </MapContainer>
      <div className="legend">
        <strong>Value{unit ? ` (${unit})` : ''}</strong>
        {max > min
          ? RAMP.map((c, i) => (
              <div key={c}><i style={{ background: c }} />{fmt(min + step * i)} – {fmt(min + step * (i + 1))}</div>
            ))
          : <div className="muted">No range</div>}
        <div><i style={{ background: GREY }} />Zero / small denominator / no value</div>
        <div className="muted">Zero ≠ absent</div>
      </div>
    </div>
  );
}
