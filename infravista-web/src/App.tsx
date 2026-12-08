import { useEffect, useMemo, useState } from 'react';
import './App.css';
import { errMsg, getAllGridFeatures, getAreaIndicators, getHealth, getIndicators, getStudyAreas } from './api';
import type { Category, GridFeature, Indicator, StudyArea } from './types';
import MapView from './MapView';
import EvidencePanel from './EvidencePanel';
import { Candidates, Readiness, Recommendations, Scenarios } from './Reports';

type Tab = 'map' | 'readiness' | 'recs' | 'candidates' | 'scenarios';
const TABS: [Tab, string][] = [
  ['map', 'Map'], ['readiness', 'Readiness'], ['recs', 'Recommendations'],
  ['candidates', 'Candidates'], ['scenarios', 'Scenarios (synthetic)'],
];
const GROUPS: [Category, string][] = [['facilities', 'Facilities'], ['roads', 'Roads'], ['water', 'Water'], ['other', 'Other']];

export default function App() {
  const [areas, setAreas] = useState<StudyArea[]>([]);
  const [indicators, setIndicators] = useState<Indicator[]>([]);
  const [available, setAvailable] = useState<Set<string> | null>(null);
  const [areaId, setAreaId] = useState('');
  const [indId, setIndId] = useState('');
  const [tab, setTab] = useState<Tab>('map');
  const [features, setFeatures] = useState<GridFeature[]>([]);
  const [selected, setSelected] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [online, setOnline] = useState<boolean | null>(null);

  useEffect(() => {
    getHealth().then(() => setOnline(true)).catch(() => setOnline(false));
    Promise.all([getStudyAreas(), getIndicators()])
      .then(([a, i]) => {
        setAreas(a); setIndicators(i);
        if (a[0]) setAreaId(a[0].id);
        if (i[0]) setIndId(i[0].id);
      })
      .catch((e) => setError(errMsg(e)));
  }, []);

  useEffect(() => {
    if (!areaId) return;
    let off = false;
    getAreaIndicators(areaId)
      .then((l) => { if (!off) setAvailable(l.length ? new Set(l.map((x) => x.id)) : null); })
      .catch(() => { if (!off) setAvailable(null); });
    return () => { off = true; };
  }, [areaId]);

  useEffect(() => {
    if (!areaId || !indId) return;
    let off = false;
    setLoading(true); setError(''); setSelected(null);
    getAllGridFeatures(areaId, indId)
      .then((f) => { if (!off) setFeatures(f); })
      .catch((e) => { if (!off) { setFeatures([]); setError(errMsg(e)); } })
      .finally(() => { if (!off) setLoading(false); });
    return () => { off = true; };
  }, [areaId, indId]);

  const ind = useMemo(() => indicators.find((x) => x.id === indId), [indicators, indId]);
  const sel = selected !== null ? features[selected]?.properties ?? null : null;

  return (
    <div className="app">
      <header>
        <h1>InfraVista</h1>
        <span className={`dot ${online === null ? '' : online ? 'on' : 'off'}`} />
        <span className="muted">{online === null ? 'checking API…' : online ? 'API online' : 'API offline'}</span>
      </header>
      <div className="banner">
        Screening prototype: not independently validated; OSM completeness unverified; rights review pending; zero ≠ absent
      </div>

      <div className="body">
        <aside className="left">
          <label>Study area
            <select value={areaId} onChange={(e) => setAreaId(e.target.value)}>
              {areas.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
            </select>
          </label>
          <label>Date filter
            <input type="date" disabled title="The API has no date filter" />
            <small className="muted">Not supported by the API</small>
          </label>
          <h4>Indicator</h4>
          {GROUPS.map(([cat, label]) => {
            const list = indicators.filter((x) => x.category === cat);
            if (!list.length) return null;
            return (
              <div key={cat} className="group">
                <h5>{label}</h5>
                {list.map((x) => (
                  <label key={x.id} className={`radio ${available && !available.has(x.id) ? 'dim' : ''}`}>
                    <input type="radio" name="ind" checked={indId === x.id} onChange={() => setIndId(x.id)} />
                    {x.name}
                  </label>
                ))}
              </div>
            );
          })}
        </aside>

        <main>
          <nav className="tabs">
            {TABS.map(([k, l]) => <button key={k} className={tab === k ? 'active' : ''} onClick={() => setTab(k)}>{l}</button>)}
          </nav>
          {error && <div className="error">{error}</div>}
          {tab === 'map' && (
            <div className="mapbox">
              {loading && <div className="overlay">Loading cells…</div>}
              <MapView features={features} selected={selected} onSelect={setSelected} unit={ind?.unit ?? ''} />
            </div>
          )}
          {tab === 'readiness' && areaId && <Readiness areaId={areaId} />}
          {tab === 'recs' && areaId && <Recommendations areaId={areaId} />}
          {tab === 'candidates' && <Candidates />}
          {tab === 'scenarios' && <Scenarios />}
        </main>

        <EvidencePanel props={sel} title={`${ind?.name ?? ''} · ${areaId}`} />
      </div>
    </div>
  );
}