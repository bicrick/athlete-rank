import { useMemo, useState } from "react";
import type { CoverageFile } from "../lib/types";

export function Coverage({ data }: { data: CoverageFile }) {
  const [q, setQ] = useState("");
  const [integralOnly, setIntegralOnly] = useState(true);

  const rows = useMemo(() => {
    const qq = q.trim().toLowerCase();
    return data.rows
      .filter((r) => !integralOnly || r.in_integral)
      .filter(
        (r) =>
          !qq ||
          r.sport.toLowerCase().includes(qq) ||
          r.league.toLowerCase().includes(qq) ||
          r.metric.toLowerCase().includes(qq) ||
          r.source.toLowerCase().includes(qq),
      );
  }, [data.rows, q, integralOnly]);

  return (
    <section className="section" id="coverage">
      <h2 className="section__title">Coverage</h2>
      <p className="section__lede">
        Every stream we score, with years, pool size, and source. Gaps stay gaps — nothing here is
        estimated to fill a blank.
      </p>

      <ul className="caveat-list" style={{ marginBottom: "1.25rem" }}>
        {data.gaps.map((g) => (
          <li key={g}>{g}</li>
        ))}
      </ul>

      <div className="controls">
        <div className="control" style={{ flex: 1 }}>
          <label htmlFor="cov-search">Filter</label>
          <input
            id="cov-search"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Sport, league, source…"
          />
        </div>
        <div className="seg" role="group" aria-label="Coverage filter">
          <button
            type="button"
            aria-pressed={integralOnly}
            onClick={() => setIntegralOnly(true)}
          >
            Integral streams
          </button>
          <button
            type="button"
            aria-pressed={!integralOnly}
            onClick={() => setIntegralOnly(false)}
          >
            All metrics
          </button>
        </div>
      </div>

      <div style={{ overflowX: "auto" }}>
        <table className="cov-table">
          <thead>
            <tr>
              <th>Sport</th>
              <th>League</th>
              <th>Metric</th>
              <th>Years</th>
              <th>Seasons</th>
              <th>Athletes</th>
              <th>Source</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={`${r.sport}-${r.league}-${r.metric}`}>
                <td>{r.sport}</td>
                <td>{r.league}</td>
                <td>{r.metric}</td>
                <td className="mono">{r.years}</td>
                <td className="mono">{r.seasons}</td>
                <td className="mono">{r.athletes}</td>
                <td className="muted" style={{ maxWidth: "18rem" }}>
                  {r.source}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!rows.length && <p className="empty">No coverage rows match that filter.</p>}
    </section>
  );
}
