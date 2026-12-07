import { useEffect, useMemo, useState } from "react";
import { loadStream } from "../lib/data";
import type { StreamCatalogItem, StreamFile, StreamYear } from "../lib/types";

const Z_MIN = -3;
const Z_MAX = 6;

function xPos(z: number) {
  const t = (z - Z_MIN) / (Z_MAX - Z_MIN);
  return `${Math.min(100, Math.max(0, t * 100))}%`;
}

export function NumberLines({
  catalog,
  onSelectAthlete,
}: {
  catalog: StreamCatalogItem[];
  onSelectAthlete: (name: string, id?: string) => void;
}) {
  const [slug, setSlug] = useState(catalog[0]?.slug ?? "mlb-batting-al");
  const [stream, setStream] = useState<StreamFile | null>(null);
  const [loading, setLoading] = useState(false);
  const [yearIdx, setYearIdx] = useState(0);
  const [windowSize, setWindowSize] = useState(12);
  const [tip, setTip] = useState<{ x: number; y: number; text: string } | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    loadStream(slug)
      .then((data) => {
        if (cancelled) return;
        setStream(data);
        setYearIdx(Math.max(0, data.years.length - windowSize));
      })
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
  }, [slug]);

  const visible: StreamYear[] = useMemo(() => {
    if (!stream) return [];
    return stream.years.slice(yearIdx, yearIdx + windowSize);
  }, [stream, yearIdx, windowSize]);

  const meta = catalog.find((c) => c.slug === slug);

  return (
    <section className="section" id="lines">
      <h2 className="section__title">Per-season number lines</h2>
      <p className="section__lede">
        Each row is one season’s field on a shared scale: every qualified athlete is a dot, gold is
        the leader, cinder is second, and the red bar is the gap we bank when someone finishes #1.
        Scrub through years and hover a dot for name and value.{" "}
        <a href="#methods">Why this scale →</a>
      </p>

      <div className="controls">
        <div className="control" style={{ minWidth: "18rem" }}>
          <label htmlFor="stream">League / metric</label>
          <select id="stream" value={slug} onChange={(e) => setSlug(e.target.value)}>
            {catalog.map((c) => (
              <option key={c.slug} value={c.slug}>
                {c.label}
              </option>
            ))}
          </select>
        </div>
        <div className="control">
          <label htmlFor="window">Rows shown</label>
          <select
            id="window"
            value={windowSize}
            onChange={(e) => setWindowSize(Number(e.target.value))}
          >
            {[8, 12, 16, 24].map((n) => (
              <option key={n} value={n}>
                {n} seasons
              </option>
            ))}
          </select>
        </div>
      </div>

      {stream && (
        <div className="controls" style={{ alignItems: "center" }}>
          <div className="control" style={{ flex: 1, minWidth: "14rem" }}>
            <label htmlFor="scrub">
              Years {visible[0]?.y ?? "—"}–{visible.at(-1)?.y ?? "—"}
              {meta ? ` · ${meta.ymin}–${meta.ymax}` : ""}
            </label>
            <input
              id="scrub"
              type="range"
              min={0}
              max={Math.max(0, stream.years.length - windowSize)}
              value={Math.min(yearIdx, Math.max(0, stream.years.length - windowSize))}
              onChange={(e) => setYearIdx(Number(e.target.value))}
            />
          </div>
          <p className="muted mono" style={{ margin: 0 }}>
            scale {Z_MIN} → {Z_MAX} SD
          </p>
        </div>
      )}

      {loading && <p className="muted">Loading stream…</p>}

      <div className="lines-wrap">
        {visible.map((yr) => {
          const leader = yr.dots[0];
          const runner = yr.dots[1];
          const gapLeft = Math.min(leader?.z ?? 0, runner?.z ?? 0);
          const gapWidth = Math.abs((leader?.z ?? 0) - (runner?.z ?? 0));
          return (
            <div className="line-row" key={yr.y}>
              <div className="line-row__year">{yr.y}</div>
              <div className="line-track" aria-label={`${yr.y} field`}>
                <div className="line-track__zero" style={{ left: xPos(0) }} />
                {leader && runner && (
                  <div
                    className="line-gap"
                    style={{
                      left: xPos(gapLeft),
                      width: `${(gapWidth / (Z_MAX - Z_MIN)) * 100}%`,
                    }}
                  />
                )}
                {yr.dots.map((d, i) => (
                  <button
                    key={`${d.id}-${i}`}
                    type="button"
                    className={`line-dot${i === 0 ? " leader" : i === 1 ? " runner" : ""}`}
                    style={{ left: xPos(d.z) }}
                    aria-label={`${d.n}, z ${d.z}`}
                    onClick={() => onSelectAthlete(d.n, d.id)}
                    onMouseEnter={(e) =>
                      setTip({
                        x: e.clientX,
                        y: e.clientY,
                        text: `${d.n} · z ${d.z.toFixed(2)} · value ${d.v} · rank ${d.r}/${yr.N}`,
                      })
                    }
                    onMouseMove={(e) =>
                      setTip((t) => (t ? { ...t, x: e.clientX, y: e.clientY } : t))
                    }
                    onMouseLeave={() => setTip(null)}
                  />
                ))}
              </div>
            </div>
          );
        })}
      </div>

      {tip && (
        <div className="tooltip" style={{ left: tip.x + 12, top: tip.y + 12 }}>
          {tip.text}
        </div>
      )}
    </section>
  );
}
