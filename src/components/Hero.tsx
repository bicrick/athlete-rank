import type { MetaFile } from "../lib/types";

export function Hero({ meta }: { meta: MetaFile }) {
  return (
    <header className="hero" id="top">
      <div className="hero__inner">
        <h1 className="hero__brand">The Most Dominant Athletes of All Time, by the Numbers</h1>
        <p className="hero__sub">
          How far the #1 athlete stood above the rest of the field — banked every season they led,
          then scaled so a typical title is worth about 1 in every sport. Real data across baseball
          (1876+), chess, F1, golf, hockey, tennis, soccer, track, cricket, WNBA, and the NFL.
        </p>
        <div className="hero__cta">
          <a className="primary" href="#rankings">
            Explore the rankings
          </a>
          <a href="#coverage">Coverage</a>
          <a href="#methods">How scoring works</a>
        </div>
        <p className="hero__metric-note">Top 10 by per-sport normalized integral</p>
        <div className="hero__ladder" aria-label="Top ten by per-sport normalized dominance integral">
          {meta.headline.integralTop.map(([name, score, years], i) => (
            <div
              className="hero__ladder-row"
              key={name}
              style={{ animationDelay: `${120 + i * 70}ms` }}
            >
              <span>{String(i + 1).padStart(2, "0")}</span>
              <span>
                {name}
                <span className="muted" style={{ marginLeft: "0.5rem", fontWeight: 500 }}>
                  {years}× #1
                </span>
              </span>
              <span>{score.toFixed(1)}</span>
            </div>
          ))}
        </div>
      </div>
    </header>
  );
}
