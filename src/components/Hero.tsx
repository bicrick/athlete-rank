import type { MetaFile } from "../lib/types";

export function Hero({ meta }: { meta: MetaFile }) {
  return (
    <header className="hero" id="top">
      <div className="hero__inner">
        <h1 className="hero__brand">The Most Dominant Athletes of All Time, by the Numbers</h1>
        <p className="hero__sub">
          A leave-one-out, season-by-season measure of how far the #1 athlete stood above the rest of
          the field — then summed across every year they led. Real data across baseball, basketball,
          hockey, tennis, soccer, track, cricket, golf, and the NFL.
        </p>
        <div className="hero__cta">
          <a className="primary" href="#rankings">
            Explore the rankings
          </a>
          <a href="#lines">Season number lines</a>
          <a href="#methods">Methods & caveats</a>
        </div>
        <div className="hero__ladder" aria-label="Top ten by raw dominance integral">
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
              <span>{score.toFixed(2)}</span>
            </div>
          ))}
        </div>
      </div>
    </header>
  );
}
