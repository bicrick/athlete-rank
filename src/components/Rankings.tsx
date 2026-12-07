import { useMemo, useState } from "react";
import type { MethodKey, PeakRow, RankingAthlete, RankingsFile } from "../lib/types";
import { sportColor } from "../lib/data";

const PEAK_METHODS = [
  { key: "z_adj", label: "Pool-adjusted z" },
  { key: "z", label: "Leave-one-out z" },
  { key: "z_robust_adj", label: "Robust pool-adj z" },
  { key: "z_raw_adj", label: "Raw-value pool-adj z" },
] as const;

type PeakMethod = (typeof PEAK_METHODS)[number]["key"];
type Mode = "integral" | "peak";

export function Rankings({
  data,
  peaks,
  onSelectAthlete,
}: {
  data: RankingsFile;
  peaks: PeakRow[];
  onSelectAthlete: (name: string, id?: string) => void;
}) {
  const [mode, setMode] = useState<Mode>("integral");
  const [method, setMethod] = useState<MethodKey>("total");
  const [peakMethod, setPeakMethod] = useState<PeakMethod>("z_adj");
  const [sport, setSport] = useState("All");
  const [q, setQ] = useState("");

  const methodMeta = data.methods.find((m) => m.key === method)!;

  const rows = useMemo(() => {
    if (mode === "peak") {
      const scored = peaks
        .map((p) => ({
          ...p,
          score: (p[peakMethod] as number | null) ?? -Infinity,
        }))
        .filter((p) => Number.isFinite(p.score))
        .sort((a, b) => b.score - a.score);
      return scored
        .filter((p) => sport === "All" || p.sport === sport)
        .filter((p) => !q || p.name.toLowerCase().includes(q.toLowerCase()))
        .slice(0, 60);
    }

    return [...data.athletes]
      .filter((a) => sport === "All" || a.sport === sport)
      .filter((a) => !q || a.name.toLowerCase().includes(q.toLowerCase()))
      .sort((a, b) => b[method] - a[method])
      .slice(0, 80);
  }, [mode, data.athletes, peaks, method, peakMethod, sport, q]);

  const maxScore =
    mode === "integral"
      ? Math.max(...(rows as RankingAthlete[]).map((r) => r[method]), 1)
      : Math.max(...(rows as (PeakRow & { score: number })[]).map((r) => r.score), 1);

  return (
    <section className="section" id="rankings">
      <h2 className="section__title">Career & peak rankings</h2>
      <p className="section__lede">
        Toggle scoring to see how the order shifts. Raw integral rewards long stretches at #1;
        per-sport normalization lifts Gretzky and Bolt. Peak view ranks single seasons.
      </p>

      <div className="controls">
        <div className="seg" role="group" aria-label="Ranking mode">
          <button type="button" aria-pressed={mode === "integral"} onClick={() => setMode("integral")}>
            Dominance integral
          </button>
          <button type="button" aria-pressed={mode === "peak"} onClick={() => setMode("peak")}>
            Peak season
          </button>
        </div>

        {mode === "integral" ? (
          <div className="control" style={{ minWidth: "16rem" }}>
            <label htmlFor="method">Scoring method</label>
            <select
              id="method"
              value={method}
              onChange={(e) => setMethod(e.target.value as MethodKey)}
            >
              {data.methods.map((m) => (
                <option key={m.key} value={m.key}>
                  {m.label}
                </option>
              ))}
            </select>
          </div>
        ) : (
          <div className="control" style={{ minWidth: "16rem" }}>
            <label htmlFor="peak-method">Peak metric</label>
            <select
              id="peak-method"
              value={peakMethod}
              onChange={(e) => setPeakMethod(e.target.value as PeakMethod)}
            >
              {PEAK_METHODS.map((m) => (
                <option key={m.key} value={m.key}>
                  {m.label}
                </option>
              ))}
            </select>
          </div>
        )}

        <div className="control">
          <label htmlFor="sport">Sport</label>
          <select id="sport" value={sport} onChange={(e) => setSport(e.target.value)}>
            <option>All</option>
            {data.sports.map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </div>

        <div className="control" style={{ flex: 1, minWidth: "12rem" }}>
          <label htmlFor="search">Search athlete</label>
          <input
            id="search"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Ruth, Serena, Messi…"
          />
        </div>
      </div>

      <p className="muted" style={{ marginTop: 0 }}>
        {mode === "integral"
          ? `${methodMeta.label} · ${methodMeta.unit}`
          : "Single-season peaks · Bradman ranks high across alternate scorings"}
      </p>

      <div style={{ overflowX: "auto" }}>
        <table className="rank-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Athlete</th>
              <th>Sport</th>
              <th>{mode === "integral" ? "Score" : "z"}</th>
              <th className="hide-sm">{mode === "integral" ? "Years at #1" : "Season"}</th>
              <th className="hide-sm">Context</th>
            </tr>
          </thead>
          <tbody>
            {mode === "integral"
              ? (rows as RankingAthlete[]).map((a, i) => (
                  <tr key={a.id} onClick={() => onSelectAthlete(a.name, a.id)}>
                    <td className="mono">{i + 1}</td>
                    <td>
                      <strong>{a.name}</strong>
                    </td>
                    <td>
                      <span className="pill-sport" style={{ color: sportColor(a.sport) }}>
                        {a.sport}
                      </span>
                    </td>
                    <td>
                      <div style={{ display: "grid", gap: 4 }}>
                        <span className="score">{a[method].toFixed(2)}</span>
                        <div className="bar">
                          <i style={{ width: `${(100 * a[method]) / maxScore}%` }} />
                        </div>
                      </div>
                    </td>
                    <td className="hide-sm mono">{a.years}</td>
                    <td className="hide-sm muted">
                      {a.first}–{a.last}
                    </td>
                  </tr>
                ))
              : (rows as (PeakRow & { score: number })[]).map((p, i) => (
                  <tr key={`${p.name}-${p.season}-${p.metric}`} onClick={() => onSelectAthlete(p.name)}>
                    <td className="mono">{i + 1}</td>
                    <td>
                      <strong>{p.name}</strong>
                    </td>
                    <td>
                      <span className="pill-sport" style={{ color: sportColor(p.sport) }}>
                        {p.sport}
                      </span>
                    </td>
                    <td>
                      <div style={{ display: "grid", gap: 4 }}>
                        <span className="score">{p.score.toFixed(2)}</span>
                        <div className="bar">
                          <i style={{ width: `${(100 * p.score) / maxScore}%` }} />
                        </div>
                      </div>
                    </td>
                    <td className="hide-sm mono">{p.season}</td>
                    <td className="hide-sm muted">
                      {p.metric.replace(/\s*\(.*$/, "")} · N={p.N}
                    </td>
                  </tr>
                ))}
          </tbody>
        </table>
      </div>
      {!rows.length && <p className="empty">No athletes match those filters.</p>}
    </section>
  );
}
