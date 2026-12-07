import { useEffect, useMemo, useState } from "react";
import type { RaceSeries } from "../lib/types";

const PALETTE = [
  "#1f5c45",
  "#c45c1a",
  "#2a5f8f",
  "#9a4e2c",
  "#c9a227",
  "#4a7c59",
  "#8b3d5a",
  "#5a4a2a",
  "#a33b2b",
  "#2f6b3a",
  "#6b3f1f",
  "#3d6b4f",
  "#1a4a6b",
  "#7a5c2e",
  "#355c3a",
  "#6b2f45",
];

export function RaceChart({ series }: { series: RaceSeries[] }) {
  const [active, setActive] = useState<Set<string>>(
    () => new Set(series.slice(0, 8).map((s) => s.id)),
  );
  const [progress, setProgress] = useState(1);
  const [playing, setPlaying] = useState(false);

  const { minY, maxY, maxV, paths } = useMemo(() => {
    const selected = series.filter((s) => active.has(s.id));
    const years = selected.flatMap((s) => s.pts.map((p) => p[0]));
    const vals = selected.flatMap((s) => s.pts.map((p) => p[1]));
    const minY = Math.min(...years, 1900);
    const maxY = Math.max(...years, 2025);
    const maxV = Math.max(...vals, 1);
    const w = 1000;
    const h = 420;
    const pad = { l: 48, r: 72, t: 16, b: 36 };
    const x = (y: number) => pad.l + ((y - minY) / (maxY - minY)) * (w - pad.l - pad.r);
    const y = (v: number) => pad.t + (1 - v / maxV) * (h - pad.t - pad.b);

    const paths = selected.map((s, i) => {
      const color = PALETTE[series.findIndex((x) => x.id === s.id) % PALETTE.length];
      const cutoff = minY + progress * (maxY - minY);
      const pts = s.pts.filter((p) => p[0] <= cutoff);
      if (!pts.length) return { ...s, color, d: "", tip: null as null | { x: number; y: number; v: number } };
      // step-ish polyline through cumulative points
      let d = `M ${x(pts[0][0])} ${y(pts[0][1])}`;
      for (let j = 1; j < pts.length; j++) {
        d += ` L ${x(pts[j][0])} ${y(pts[j][1])}`;
      }
      const last = pts[pts.length - 1];
      return {
        ...s,
        color,
        d,
        tip: { x: x(last[0]), y: y(last[1]), v: last[1] },
        i,
      };
    });

    return { minY, maxY, maxV, paths, w, h, pad, x, y };
  }, [series, active, progress]);

  useEffect(() => {
    if (!playing) return;
    let raf = 0;
    let start = performance.now();
    const dur = 6000;
    const tick = (t: number) => {
      const p = Math.min(1, (t - start) / dur);
      setProgress(p);
      if (p < 1) raf = requestAnimationFrame(tick);
      else setPlaying(false);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [playing]);

  const w = 1000;
  const h = 420;
  const pad = { l: 48, r: 72, t: 16, b: 36 };
  const xScale = (y: number) => pad.l + ((y - minY) / (maxY - minY)) * (w - pad.l - pad.r);
  const yScale = (v: number) => pad.t + (1 - v / maxV) * (h - pad.t - pad.b);

  const toggle = (id: string) => {
    setActive((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        if (next.size > 1) next.delete(id);
      } else if (next.size < 8) next.add(id);
      return next;
    });
  };

  return (
    <section className="section" id="race">
      <h2 className="section__title">Running total: cumulative integral</h2>
      <p className="section__lede">
        Watch normalized #1 gaps stack over calendar time — Ruth climbs toward 31; Tiger and
        Kasparov join the field. Scrub the years or hit play; toggle up to eight careers.
      </p>

      <div className="controls">
        <button
          type="button"
          className="seg"
          style={{ padding: "0.45rem 0.8rem", fontFamily: "var(--font-display)", fontWeight: 700 }}
          onClick={() => {
            setProgress(0);
            setPlaying(true);
          }}
        >
          Play race
        </button>
        <div className="control" style={{ flex: 1 }}>
          <label htmlFor="race-scrub">
            Through {Math.round(minY + progress * (maxY - minY))}
          </label>
          <input
            id="race-scrub"
            type="range"
            min={0}
            max={1000}
            value={Math.round(progress * 1000)}
            onChange={(e) => {
              setPlaying(false);
              setProgress(Number(e.target.value) / 1000);
            }}
          />
        </div>
      </div>

      <svg className="race-svg" viewBox={`0 0 ${w} ${h}`} role="img" aria-label="Cumulative dominance race">
        {[0, 0.25, 0.5, 0.75, 1].map((t) => {
          const v = t * maxV;
          return (
            <g key={t}>
              <line
                x1={pad.l}
                x2={w - pad.r}
                y1={yScale(v)}
                y2={yScale(v)}
                stroke="#c5d0c3"
                strokeWidth={1}
              />
              <text x={8} y={yScale(v) + 4} fontSize={11} fill="#3a4a41" fontFamily="JetBrains Mono, monospace">
                {v.toFixed(1)}
              </text>
            </g>
          );
        })}
        {[minY, Math.round((minY + maxY) / 2), maxY].map((yr) => (
          <text
            key={yr}
            x={xScale(yr)}
            y={h - 10}
            textAnchor="middle"
            fontSize={12}
            fill="#3a4a41"
            fontFamily="Archivo Narrow, sans-serif"
          >
            {yr}
          </text>
        ))}
        {paths.map((p) =>
          p.d ? (
            <g key={p.id}>
              <path d={p.d} fill="none" stroke={p.color} strokeWidth={2.5} strokeLinejoin="round" />
              {p.tip && (
                <>
                  <circle cx={p.tip.x} cy={p.tip.y} r={4} fill={p.color} />
                  <text
                    x={p.tip.x + 6}
                    y={p.tip.y - 6}
                    fontSize={11}
                    fill={p.color}
                    fontFamily="Archivo Narrow, sans-serif"
                    fontWeight={700}
                  >
                    {p.name.split(" ").at(-1)} {p.tip.v.toFixed(1)}
                  </text>
                </>
              )}
            </g>
          ) : null,
        )}
      </svg>

      <div className="race-legend">
        {series.map((s, i) => (
          <button
            key={s.id}
            type="button"
            className={active.has(s.id) ? "on" : ""}
            onClick={() => toggle(s.id)}
          >
            <span className="swatch" style={{ background: PALETTE[i % PALETTE.length] }} />
            {s.name}
          </button>
        ))}
      </div>
    </section>
  );
}
