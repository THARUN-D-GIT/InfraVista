import type { ReactNode } from 'react';
import { pretty } from './cells';

/** Generic renderer so report content shows up even if field names differ from my assumptions. */
export function Value({ v }: { v: unknown }): ReactNode {
  if (v === null || v === undefined || v === '') return <span className="muted">—</span>;
  if (Array.isArray(v))
    return v.length === 0 ? <span className="muted">none</span>
      : <ul>{v.map((x, i) => <li key={i}><Value v={x} /></li>)}</ul>;
  if (typeof v === 'object')
    return (
      <dl>
        {Object.entries(v as Record<string, unknown>).map(([k, x]) => (
          <div key={k}><dt>{pretty(k)}</dt><dd><Value v={x} /></dd></div>
        ))}
      </dl>
    );
  return <>{String(v)}</>;
}
