import type { Json } from './types';
import { toList } from './cells';

const FIELDS: [string, string][] = [
  ['value', 'Value'], ['units', 'Units'], ['denominator', 'Denominator'],
  ['coverage_fraction', 'Coverage fraction'], ['source_ids', 'Source IDs'],
  ['control_id', 'Control ID'], ['run_id', 'Run ID'],
];

function fmt(v: unknown): string {
  if (v === undefined || v === null || v === '') return '—';
  const n = typeof v === 'number' ? v : typeof v === 'string' && v.trim() !== '' ? Number(v) : NaN;
  if (Number.isFinite(n)) return Number.isInteger(n) ? String(n) : n.toPrecision(4);
  return String(v);
}

export default function EvidencePanel({ props, title }: { props: Json | null; title: string }) {
  if (!props) return <aside className="right"><h3>Evidence</h3><p className="muted">Click a grid cell on the map.</p></aside>;
  const flags = toList(props.quality_flags);
  return (
    <aside className="right">
      <h3>Evidence</h3>
      <p className="muted">{title}</p>
      <dl className="kv">
        {FIELDS.map(([k, label]) => {
          const shown = k === 'source_ids' ? toList(props[k]).join(', ') : fmt(props[k]);
          return <div key={k}><dt>{label}</dt><dd>{shown || '—'}</dd></div>;
        })}
      </dl>
      <h4>Quality flags</h4>
      {flags.length ? <div className="chips">{flags.map((f) => <span key={f} className="chip">{f}</span>)}</div>
        : <p className="muted">none</p>}
    </aside>
  );
}