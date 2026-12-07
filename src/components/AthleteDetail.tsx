import { useEffect, useMemo, useState } from "react";
import { loadAthlete, sportColor } from "../lib/data";
import type { AthleteDetail, AthleteIndexRow } from "../lib/types";

export function AthleteDetailView({
  index,
  focusName,
  focusId,
  embedded = false,
}: {
  index: AthleteIndexRow[];
  focusName?: string;
  focusId?: string;
  embedded?: boolean;
}) {
  const initial =
    index.find((a) => a.id === focusId) ||
    index.find((a) => a.name === focusName) ||
    index[0];

  const [primaryFile, setPrimaryFile] = useState(initial?.file ?? "");
  const [primary, setPrimary] = useState<AthleteDetail | null>(null);
  const [compareIds, setCompareIds] = useState<string[]>([]);
  const [compareData, setCompareData] = useState<AthleteDetail[]>([]);
  const [q, setQ] = useState("");

  useEffect(() => {
    const hit =
      index.find((a) => a.id === focusId) || index.find((a) => a.name === focusName);
    if (hit) setPrimaryFile(hit.file);
  }, [focusName, focusId, index]);

  useEffect(() => {
    if (!primaryFile) return;
    let cancelled = false;
    setPrimary(null);
    loadAthlete(primaryFile).then((data) => {
      if (!cancelled) setPrimary(data);
    });
    return () => {
      cancelled = true;
    };
  }, [primaryFile]);

  useEffect(() => {
    Promise.all(
      compareIds.map((id) => {
        const row = index.find((a) => a.id === id);
        return row ? loadAthlete(row.file) : Promise.resolve(null);
      }),
    ).then((rows) => setCompareData(rows.filter(Boolean) as AthleteDetail[]));
  }, [compareIds, index]);

  const filteredIndex = useMemo(() => {
    const qq = q.trim().toLowerCase();
    if (!qq) return index.slice(0, 40);
    return index.filter((a) => a.name.toLowerCase().includes(qq)).slice(0, 40);
  }, [index, q]);

  const overlay = useMemo(() => {
    if (!primary) return [];
    return [primary, ...compareData];
  }, [primary, compareData]);

  const toggleCompare = (id: string) => {
    setCompareIds((prev) => {
      if (prev.includes(id)) return prev.filter((x) => x !== id);
      if (prev.length >= 3) return [...prev.slice(1), id];
      return [...prev, id];
    });
  };

  if (!primary) {
    return (
      <div id="athlete" className="athlete-fig">
        <p className="muted">Loading athlete detail…</p>
      </div>
    );
  }

  const seasons = [...primary.seasons].sort(
    (a, b) => a.y - b.y || (a.rank ?? 0) - (b.rank ?? 0),
  );

  const body = (
    <>
      <div className="athlete-fig__head">
        <h3 className="athlete-fig__name">{primary.name}</h3>
        <p className="athlete-fig__meta">
          <span className="sport-mark" style={{ color: sportColor(primary.sport) }}>
            {primary.sport}
          </span>
          {primary.fieldDominance
            ? ` · field dominance ${primary.fieldDominance.total_norm.toFixed(1)} norm / ${primary.fieldDominance.total.toFixed(2)} raw · ${primary.fieldDominance.years} contributing seasons (${primary.fieldDominance.first}–${primary.fieldDominance.last})`
            : primary.integral
              ? ` · integral ${primary.integral.total_norm.toFixed(1)} norm · ${primary.integral.years} seasons at #1`
              : " · career field positions on primary streams"}
        </p>
      </div>

      <div className="controls">
        <div className="control" style={{ flex: 1 }}>
          <label htmlFor="athlete-search">Open another athlete</label>
          <input
            id="athlete-search"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search detail index…"
          />
        </div>
      </div>

      <div className="compare-chips">
        {filteredIndex.map((a) => (
          <button
            key={a.id}
            type="button"
            className={a.file === primaryFile || compareIds.includes(a.id) ? "on" : ""}
            onClick={() => {
              if (a.file === primaryFile) return;
              setPrimaryFile(a.file);
            }}
            onContextMenu={(e) => {
              e.preventDefault();
              if (a.id !== primary.id) toggleCompare(a.id);
            }}
            title="Tap to open · long-press/right-click to overlay compare"
          >
            {a.name}
          </button>
        ))}
      </div>
      <p className="muted athlete-hint">
        Tap a name to open. Long-press or right-click up to three others to overlay on the
        cumulative chart.
      </p>

      <div className="detail-grid">
        <div className="panel">
          <h3>Field position by season</h3>
          <div className="table-scroll">
            <table className="essay-table">
              <thead>
                <tr>
                  <th>Year</th>
                  <th>Stream</th>
                  <th>Rank</th>
                  <th>z</th>
                  <th>Excess</th>
                </tr>
              </thead>
              <tbody>
                {seasons.map((s, i) => (
                  <tr key={`${primary.id}-${s.y}-${s.stream}-${s.league ?? ""}-${i}`}>
                    <td className="mono">{s.y}</td>
                    <td>
                      {s.stream}
                      {s.league ? ` · ${s.league}` : ""}
                    </td>
                    <td className="mono">
                      {s.rank != null && s.N != null ? `${s.rank}/${s.N}` : "—"}
                    </td>
                    <td className="mono">{s.z.toFixed(2)}</td>
                    <td className="mono">
                      {s.excess_norm != null
                        ? s.excess_norm.toFixed(2)
                        : s.excess != null
                          ? s.excess.toFixed(2)
                          : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {!seasons.length && (
              <p className="muted">No primary-stream seasons in the detail index for this athlete.</p>
            )}
          </div>
        </div>

        <div className="panel">
          <h3>Cumulative integral overlay</h3>
          <CompareChart series={overlay} />
          {!!compareData.length && (
            <div className="compare-chips" style={{ marginTop: "0.75rem" }}>
              {compareData.map((c) => (
                <button key={c.id} type="button" className="on" onClick={() => toggleCompare(c.id)}>
                  Remove {c.name}
                </button>
              ))}
            </div>
          )}
        </div>
      </div>
    </>
  );

  if (embedded) return <div id="athlete">{body}</div>;
  return (
    <section className="essay-section" id="athlete">
      {body}
    </section>
  );
}

function CompareChart({ series }: { series: AthleteDetail[] }) {
  const colors = ["#245c45", "#b85c1a", "#2a5f8f", "#8a4e2e"];
  const withCum = series.filter((s) => s.cum.length);
  if (!withCum.length) {
    return <p className="muted">No #1-season integral path for the selected athletes.</p>;
  }

  const years = withCum.flatMap((s) => s.cum.map((p) => p[0]));
  const vals = withCum.flatMap((s) => s.cum.map((p) => p[1]));
  const minY = Math.min(...years);
  const maxY = Math.max(...years);
  const maxV = Math.max(...vals, 1);
  const w = 520;
  const h = 280;
  const pad = { l: 40, r: 12, t: 12, b: 32 };
  const x = (y: number) => pad.l + ((y - minY) / Math.max(1, maxY - minY)) * (w - pad.l - pad.r);
  const y = (v: number) => pad.t + (1 - v / maxV) * (h - pad.t - pad.b);

  return (
    <svg
      className="race-svg"
      viewBox={`0 0 ${w} ${h}`}
      width="100%"
      role="img"
      aria-label="Cumulative integral comparison"
    >
      {[0, 0.5, 1].map((t) => (
        <g key={t}>
          <line
            x1={pad.l}
            x2={w - pad.r}
            y1={y(t * maxV)}
            y2={y(t * maxV)}
            stroke="#cfd5cf"
          />
          <text x={6} y={y(t * maxV) + 4} fontSize={12} fill="#5a645e" fontFamily="IBM Plex Mono, monospace">
            {(t * maxV).toFixed(0)}
          </text>
        </g>
      ))}
      {withCum.map((s, i) => {
        const d = s.cum
          .map((p, j) => `${j ? "L" : "M"} ${x(p[0])} ${y(p[1])}`)
          .join(" ");
        return (
          <g key={s.id}>
            <path d={d} fill="none" stroke={colors[i % colors.length]} strokeWidth={2.4} />
            <text
              x={x(s.cum.at(-1)![0]) + 4}
              y={y(s.cum.at(-1)![1])}
              fontSize={12}
              fill={colors[i % colors.length]}
              fontFamily="IBM Plex Sans, sans-serif"
              fontWeight={600}
            >
              {s.name.split(" ").at(-1)}
            </text>
          </g>
        );
      })}
      <text x={pad.l} y={h - 8} fontSize={12} fill="#5a645e" fontFamily="IBM Plex Sans, sans-serif">
        {minY}
      </text>
      <text
        x={w - pad.r}
        y={h - 8}
        textAnchor="end"
        fontSize={12}
        fill="#5a645e"
        fontFamily="IBM Plex Sans, sans-serif"
      >
        {maxY}
      </text>
    </svg>
  );
}
