import { useEffect, useMemo, useState } from "react";
import { sportColor } from "../../lib/data";
import {
  athletesFor,
  defaultHeadlineKey,
  headlineViews,
  scoreOf,
  sortAthletes,
  thresholdOf,
  untouchableMethods,
  type RankingViewId,
} from "../../lib/rankingConfig";
import type { RankingAthlete, RankingsFile } from "../../lib/types";

export function RankingTable({
  data,
  kind,
  onSelect,
  limit = 25,
}: {
  data: RankingsFile;
  kind: "headline" | "untouchable";
  onSelect: (name: string, id?: string) => void;
  limit?: number;
}) {
  const views = kind === "headline" ? headlineViews(data).filter((v) => v.available) : null;
  const [view, setView] = useState<RankingViewId>("career");
  const activeView = views?.find((v) => v.id === view) ?? views?.[0];

  const methods =
    kind === "headline"
      ? (activeView?.methods ?? [])
      : untouchableMethods(data);

  const [method, setMethod] = useState(
    kind === "headline"
      ? (activeView?.defaultKey ?? defaultHeadlineKey(data))
      : "total_norm",
  );
  const [sport, setSport] = useState("All");
  const [q, setQ] = useState("");

  useEffect(() => {
    if (kind !== "headline" || !activeView) return;
    const keys = activeView.methods.map((m) => m.key);
    const next = activeView.defaultKey ?? keys[0];
    if (next && !keys.includes(method)) setMethod(next);
  }, [kind, activeView, method]);

  const pool = athletesFor(data, kind, kind === "headline" ? view : undefined);
  const thr = thresholdOf(data);

  const rows = useMemo(() => {
    if (!methods.length) return [];
    return sortAthletes(pool, method)
      .filter((a) => sport === "All" || a.sport === sport)
      .filter((a) => !q || a.name.toLowerCase().includes(q.toLowerCase()))
      .slice(0, limit);
  }, [pool, method, sport, q, limit, methods.length]);

  const max = Math.max(...rows.map((a) => scoreOf(a, method)), 1);
  const methodMeta = methods.find((m) => m.key === method) ?? methods[0];
  const sports = useMemo(
    () => sortedUnique(pool.map((a) => a.sport)),
    [pool],
  );

  return (
    <div className="rank-fig">
      {views && views.length > 1 && (
        <div className="seg rank-fig__views" role="group" aria-label="Ranking lens">
          {views.map((v) => (
            <button
              key={v.id}
              type="button"
              aria-pressed={view === v.id}
              title={v.blurb ?? v.label}
              onClick={() => {
                setView(v.id);
                setMethod(v.defaultKey ?? v.methods[0]?.key ?? method);
              }}
            >
              {v.label}
            </button>
          ))}
        </div>
      )}
      {activeView?.blurb ? <p className="rank-fig__blurb">{activeView.blurb}</p> : null}
      <div className="rank-fig__controls">
        <label>
          Scoring
          <select
            value={method}
            onChange={(e) => setMethod(e.target.value)}
            disabled={!methods.length}
          >
            {methods.map((m) => (
              <option key={m.key} value={m.key}>
                {m.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Sport
          <select value={sport} onChange={(e) => setSport(e.target.value)}>
            <option>All</option>
            {sports.map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
        <label className="rank-fig__search">
          Search
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Athlete…"
          />
        </label>
      </div>
      <p className="rank-fig__unit">{methodMeta?.unit}</p>
      {kind === "headline" && method === "total" && (
        <p className="rank-fig__note">
          Raw totals sum excess above {thr} SD without sport normalization. Chess and tennis inflate
          here because their pools are truncated at the top. Prefer normalized for cross-sport
          comparison.
        </p>
      )}
      <div className="table-scroll">
        <table className="essay-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Athlete</th>
              <th>Sport</th>
              <th>Score</th>
              <th>Seasons</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((a: RankingAthlete, i) => (
              <tr key={a.id} onClick={() => onSelect(a.name, a.id)}>
                <td className="mono">{i + 1}</td>
                <td>
                  <button type="button" className="name-btn">
                    {a.name}
                  </button>
                  {a.stability ? (
                    <span className={`stability-badge is-${a.stability}`}>{a.stability}</span>
                  ) : null}
                </td>
                <td>
                  <span className="sport-mark" style={{ color: sportColor(a.sport) }}>
                    {a.sport}
                  </span>
                </td>
                <td>
                  <div className="score-cell">
                    <span className="mono">{scoreOf(a, method).toFixed(2)}</span>
                    <span className="mini-bar" aria-hidden>
                      <i style={{ width: `${(100 * scoreOf(a, method)) / max}%` }} />
                    </span>
                  </div>
                </td>
                <td className="mono">
                  {view === "per_season" ? (a.seasons_qualified ?? a.years) : a.years}
                  <span className="muted">
                    {" "}
                    · {a.first}–{a.last}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!rows.length && <p className="empty">No athletes match those filters.</p>}
    </div>
  );
}

function sortedUnique(values: string[]) {
  return [...new Set(values)].sort((a, b) => a.localeCompare(b));
}
