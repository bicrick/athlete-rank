import { useEffect, useMemo, useState, type MouseEvent, type TouchEvent } from "react";
import { loadStream } from "../lib/data";
import type { StreamCatalogItem, StreamFile } from "../lib/types";

const Z_MIN = -2;
const Z_MAX = 5;
const FIELD_BAR = 1.5;

function xPos(z: number) {
  return `${((Math.min(Z_MAX, Math.max(Z_MIN, z)) - Z_MIN) / (Z_MAX - Z_MIN)) * 100}%`;
}

export function NumberLines({
  catalog,
  onSelectAthlete,
  embedded = false,
}: {
  catalog: StreamCatalogItem[];
  onSelectAthlete: (name: string, id?: string) => void;
  embedded?: boolean;
}) {
  const [slug, setSlug] = useState(catalog[0]?.slug ?? "");
  const [stream, setStream] = useState<StreamFile | null>(null);
  const [loading, setLoading] = useState(false);
  const [windowSize, setWindowSize] = useState(8);
  const [yearIdx, setYearIdx] = useState(0);
  const [tip, setTip] = useState<{ x: number; y: number; text: string } | null>(null);

  useEffect(() => {
    if (!slug) return;
    let cancelled = false;
    setLoading(true);
    loadStream(slug)
      .then((s) => {
        if (cancelled) return;
        setStream(s);
        setYearIdx(Math.max(0, s.years.length - windowSize));
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [slug]);

  useEffect(() => {
    if (!stream) return;
    setYearIdx((i) => Math.min(i, Math.max(0, stream.years.length - windowSize)));
  }, [windowSize, stream]);

  const meta = useMemo(() => catalog.find((c) => c.slug === slug), [catalog, slug]);
  const visible = useMemo(() => {
    if (!stream) return [];
    const start = Math.min(yearIdx, Math.max(0, stream.years.length - windowSize));
    return stream.years.slice(start, start + windowSize);
  }, [stream, yearIdx, windowSize]);

  const showTip = (e: MouseEvent | TouchEvent, text: string) => {
    const point =
      "touches" in e && e.touches[0]
        ? { x: e.touches[0].clientX, y: e.touches[0].clientY }
        : "clientX" in e
          ? { x: e.clientX, y: e.clientY }
          : { x: 16, y: 16 };
    setTip({ ...point, text });
  };

  const body = (
    <>
      <div className="controls">
        <div className="control" style={{ minWidth: "12rem", flex: 1 }}>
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
            {[6, 8, 12, 16].map((n) => (
              <option key={n} value={n}>
                {n} seasons
              </option>
            ))}
          </select>
        </div>
      </div>

      {stream && (
        <div className="controls" style={{ alignItems: "center" }}>
          <div className="control" style={{ flex: 1, minWidth: "12rem" }}>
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
          <p className="muted mono scale-note">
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
                <div
                  className="line-track__bar"
                  style={{ left: xPos(FIELD_BAR) }}
                  title={`Field-dominance threshold (z = ${FIELD_BAR})`}
                />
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
                    onFocus={(e) => {
                      const r = e.currentTarget.getBoundingClientRect();
                      setTip({
                        x: r.left,
                        y: r.top - 8,
                        text: `${d.n} · z ${d.z.toFixed(2)} · value ${d.v} · rank ${d.r}/${yr.N}`,
                      });
                    }}
                    onBlur={() => setTip(null)}
                    onMouseEnter={(e) =>
                      showTip(
                        e,
                        `${d.n} · z ${d.z.toFixed(2)} · value ${d.v} · rank ${d.r}/${yr.N}`,
                      )
                    }
                    onMouseMove={(e) =>
                      setTip((t) => (t ? { ...t, x: e.clientX, y: e.clientY } : t))
                    }
                    onMouseLeave={() => setTip(null)}
                    onTouchStart={(e) =>
                      showTip(
                        e,
                        `${d.n} · z ${d.z.toFixed(2)} · value ${d.v} · rank ${d.r}/${yr.N}`,
                      )
                    }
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
    </>
  );

  if (embedded) return <div id="lines">{body}</div>;
  return (
    <section className="essay-section" id="lines">
      {body}
    </section>
  );
}
