import { getReadiness, getRecommendations } from './api';
import { useLoad } from './hooks';
import { Value } from './Value';
import { isObj, pick, pretty } from './cells';

function Status({ loading, error }: { loading: boolean; error: string }) {
  if (loading) return <p className="muted">Loading…</p>;
  if (error) return <p className="error">{error}</p>;
  return null;
}

function findSectors(d: unknown): Record<string, unknown>[] {
  if (Array.isArray(d)) return d.filter(isObj);
  if (isObj(d)) for (const v of Object.values(d)) if (Array.isArray(v) && v.length && isObj(v[0])) return v.filter(isObj);
  return [];
}

export function Readiness({ areaId }: { areaId: string }) {
  const { data, error, loading } = useLoad(() => getReadiness(areaId), `r-${areaId}`);
  const sectors = findSectors(data);
  return (
    <div className="tab">
      <h2>Demand readiness</h2>
      <Status loading={loading} error={error} />
      <div className="cards">
        {sectors.map((s, i) => {
          const name = String(pick(s, ['sector', 'name', 'sector_id', 'label']) ?? `Sector ${i + 1}`);
          const status = pick(s, ['status', 'readiness_status', 'readiness']);
          const rest = Object.fromEntries(Object.entries(s).filter(([k]) => !['sector', 'name', 'sector_id', 'label', 'status', 'readiness_status', 'readiness'].includes(k)));
          return (
            <div className="card" key={i}>
              <h3>{pretty(name)} {status !== undefined && <span className="badge">{String(status)}</span>}</h3>
              <Value v={rest} />
            </div>
          );
        })}
      </div>
      {!loading && !error && sectors.length === 0 && data !== null && <Value v={data} />}
    </div>
  );
}

export function Recommendations({ areaId }: { areaId: string }) {
  const { data, error, loading } = useLoad(() => getRecommendations(areaId), `p-${areaId}`);
  const sections = isObj(data) ? Object.entries(data) : [];
  return (
    <div className="tab">
      <h2>Planning recommendations</h2>
      <p className="muted">Evidence gaps and data-collection / quality actions. No rankings or priorities are shown.</p>
      <Status loading={loading} error={error} />
      {sections.map(([k, v]) => <div className="card" key={k}><h3>{pretty(k)}</h3><Value v={v} /></div>)}
      {!loading && !error && !isObj(data) && data !== null && <Value v={data} />}
    </div>
  );
}

async function loadStatic(path: string): Promise<unknown> {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`Static file ${path} not found. Copy it into infravista-web/public/.`);
  return res.json();
}

export function Candidates() {
  const { data, error, loading } = useLoad(() => loadStatic('/spatial_cluster_p6.geojson'), 'cand');
  const feats = isObj(data) && Array.isArray(data.features) ? (data.features as Record<string, unknown>[]) : [];
  return (
    <div className="tab">
      <h2>Candidates <span className="badge">placeholder</span></h2>
      <p className="muted">Static file spatial_cluster_p6.geojson. No candidates endpoint exists in the API.</p>
      <Status loading={loading} error={error} />
      {feats.length > 0 && <p>{feats.length} features loaded. Showing the first 20 properties blocks.</p>}
      {feats.slice(0, 20).map((f, i) => <div className="card" key={i}><Value v={f.properties} /></div>)}
    </div>
  );
}

export function Scenarios() {
  const { data, error, loading } = useLoad(() => loadStatic('/p6_synthetic_scenarios.json'), 'scen');
  return (
    <div className="tab">
      <h2>Scenarios <span className="badge warn">SYNTHETIC</span></h2>
      <p className="muted">Synthetic scenarios from p6_synthetic_scenarios.json. Not real data.</p>
      <Status loading={loading} error={error} />
      {data !== null && <div className="card"><Value v={data} /></div>}
    </div>
  );
}
