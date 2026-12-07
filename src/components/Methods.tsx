import type { MetaFile } from "../lib/types";

export function Methods({ meta }: { meta: MetaFile }) {
  return (
    <section className="section" id="methods">
      <h2 className="section__title">Method & caveats</h2>
      <p className="section__lede">
        Honest about what the numbers measure — and what they cannot. All figures on this site come
        from the attached analysis outputs; nothing was invented for presentation.
      </p>

      <div className="methods">
        <div className="panel">
          <h3>Definitions</h3>
          <dl>
            <div>
              <dt>Dominance integral</dt>
              <dd>{meta.definition.integral}</dd>
            </div>
            <div>
              <dt>Per-sport normalized</dt>
              <dd>{meta.definition.normalized}</dd>
            </div>
            <div>
              <dt>Robust (MAD)</dt>
              <dd>{meta.definition.robust}</dd>
            </div>
            <div>
              <dt>Peak season</dt>
              <dd>{meta.definition.peak}</dd>
            </div>
          </dl>
          <p className="muted" style={{ marginBottom: 0 }}>
            {meta.headline.normNote} {meta.headline.peakNote}
          </p>
        </div>

        <div className="panel">
          <h3>Coverage gaps & caveats</h3>
          <ul className="caveat-list">
            {meta.caveats.map((c) => (
              <li key={c}>{c}</li>
            ))}
          </ul>
        </div>

        <div className="panel">
          <h3>Data coverage by stream</h3>
          <div style={{ overflowX: "auto" }}>
            <table className="cov-table">
              <thead>
                <tr>
                  <th>Sport</th>
                  <th>Metric</th>
                  <th>Years</th>
                  <th>Seasons</th>
                  <th>Median N</th>
                </tr>
              </thead>
              <tbody>
                {meta.coverage.map((c) => (
                  <tr key={`${c.s}-${c.m}`}>
                    <td>{c.s}</td>
                    <td>{c.m}</td>
                    <td className="mono">{c.yrs}</td>
                    <td className="mono">{c.seasons}</td>
                    <td className="mono">{c.medN}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="panel">
          <h3>Sources</h3>
          <ul className="source-list">
            {meta.sources.map((s) => (
              <li key={s}>{s}</li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
