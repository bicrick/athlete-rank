import { Figure } from "./essay/Figure";
import type { MetaFile } from "../lib/types";
import { GapDemo } from "./GapDemo";

export function Methods({ meta }: { meta: MetaFile }) {
  const ruth = meta.ruthSeasons ?? [];
  const ruthTotal = meta.ruthTotal ?? ruth.reduce((a, r) => a + r.margin, 0);
  const thr = meta.threshold ?? 1.5;
  const sens = meta.sensitivity ?? [];
  const byThr = [1.5, 2.0, 2.5].map((t) => ({
    t,
    rows: sens.filter((r) => r.threshold === t).slice(0, 5),
  }));

  return (
    <div className="methods-flow" id="methods">
      <section className="essay-section">
        <h2>Methods</h2>
        <p>
          The scoring idea is simple: put every season on a shared ruler, keep only what clears a
          high bar, and add those surplus units across a career. The sections below unpack that
          ruler, the threshold, and the older lead-over-#2 integral.
        </p>
      </section>

      <article className="essay-section methods-block">
        <h3>One season on a shared ruler</h3>
        <p>
          You can think of our score as answering: starting from everyone else that year, how many
          typical gaps above the pack was this athlete? Line the qualified field up on a number
          line. The everyday spread of that bunch is the yardstick — a standard deviation, in
          leave-one-out form so the star does not inflate the stick.
        </p>
        <p>
          A season around five typical gaps clear of the pack is the sports equivalent of a
          7&apos;6&quot; person walking into a room of average-height adults.
        </p>
      </article>

      <Figure caption="A toy field for the scoring idea. Drag the leader: the red bar is the gap over #2; the dashed mark is the field-dominance threshold.">
        <GapDemo threshold={thr} />
      </Figure>

      <article className="essay-section methods-block">
        <h3>Field dominance</h3>
        <p>
          You can think of field dominance as keeping only the part of a season that sits above a
          high bar. Each season earns{" "}
          <span className="mono">max(0, z − {thr})</span> — how far above {thr} standard deviations
          the athlete cleared the field — then we sum those surplus units over <em>all</em>{" "}
          qualified seasons, not only seasons at #1. One athlete-season per sport group: if someone
          posts multiple stats or events in a year, we keep the best{" "}
          <span className="mono">z</span>.
        </p>
        <p>
          The surplus above {thr} SD is what matters: seasons clear of the pack still count even
          when another star is nearby.
        </p>
        <p>
          The default threshold is {thr}, not 2. At 2, a typical Formula 1 champion sits near{" "}
          <span className="mono">z ≈ 1.93</span>, so most world champions contribute nothing and the
          sport’s normalizer collapses. At {thr}, an ordinary #1-calibre season counts as about{" "}
          <strong>1.0</strong> on the normalized scale in nearly every sport.
        </p>
        <p>{meta.definition.fieldDominance}</p>
        <p>
          Women’s chess is excluded. Its thin top-50 pool inflated z-scores; chess here uses only
          the open top-100 active list. Other women’s sports stay.
        </p>
      </article>

      <article className="essay-section methods-block">
        <h3>Rate and peak windows</h3>
        <p>
          Career total rewards longevity. Two companions sit beside it:{" "}
          <strong>per season</strong> divides the career total by qualified seasons (minimum five),
          and <strong>Peak 5</strong> sums an athlete’s five strongest single-season contributions.
        </p>
        {meta.definition.rate ? <p className="muted">{meta.definition.rate}</p> : null}
        {meta.definition.peak5 ? <p className="muted">{meta.definition.peak5}</p> : null}
      </article>

      <article className="essay-section methods-block">
        <h3>Why we adjust for field size</h3>
        <p>
          In a bigger field someone will lead by more just by luck — you rolled the dice more times.
          Our <strong>pool-adjusted</strong> peak score asks how surprising the lead is given how
          many players there were. Roughly, <strong>0 means an ordinary league leader</strong> for
          that field size.
        </p>
        <p className="muted">{meta.headline.peakNote}</p>
      </article>

      <article className="essay-section methods-block">
        <h3>The older integral: banking the lead over #2</h3>
        <p>
          Each season you finish #1, measure the lead over the runner-up in those typical gaps and
          bank it. Add every deposit across a career and you get the{" "}
          <strong>dominance integral</strong> — useful for “most untouchable,” a different question
          from clearance of the whole pack.
        </p>
        {ruth.length > 0 && (
          <>
            <p>
              Babe Ruth finished #1 in {ruth.length} seasons in this dataset. His banked raw
              margins sum to <strong className="mono">{ruthTotal.toFixed(2)}</strong>
              {meta.ruthFieldDominance != null ? (
                <>
                  ; his normalized field-dominance total is{" "}
                  <strong className="mono">{meta.ruthFieldDominance.toFixed(2)}</strong>
                </>
              ) : null}
              .
            </p>
            <div className="ruth-ledger">
              <table className="cov-table">
                <thead>
                  <tr>
                    <th>Year</th>
                    <th>Banked</th>
                    <th>What happened</th>
                  </tr>
                </thead>
                <tbody>
                  {ruth.map((r) => (
                    <tr key={r.y}>
                      <td className="mono">{r.y}</td>
                      <td className="mono">{r.margin.toFixed(2)}</td>
                      <td>{r.note}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </article>

      <article className="essay-section methods-block">
        <h3>Per-sport normalized</h3>
        <p>
          You can think of the normalized score as rewriting every season in the currency of that
          sport’s usual #1-calibre year. Divide each contribution by the sport’s typical leader
          excess (or #1 gap, for the integral); a perfectly ordinary title becomes about{" "}
          <strong>1.0</strong> everywhere.
        </p>
        {meta.headline.rawNote ? <p className="muted">{meta.headline.rawNote}</p> : null}
      </article>

      <div className="essay-section">
        <details className="methods-fold" id="sensitivity">
          <summary>Threshold sensitivity</summary>
          <div className="methods-fold__body">
            <p>
              Top five by normalized field dominance at three thresholds. Raising the bar rewards
              freak peaks and shrinks sports whose ordinary champions sit near 2 SD.
            </p>
            <div className="table-scroll">
              <table className="cov-table">
                <thead>
                  <tr>
                    <th>Threshold</th>
                    <th>#</th>
                    <th>Athlete</th>
                    <th>Sport</th>
                    <th>Norm</th>
                    <th>Peak z</th>
                  </tr>
                </thead>
                <tbody>
                  {byThr.flatMap(({ t, rows }) =>
                    rows.map((r) => (
                      <tr key={`${t}-${r.rank}-${r.athlete}`}>
                        <td className="mono">{t}</td>
                        <td className="mono">{r.rank}</td>
                        <td>{r.athlete}</td>
                        <td>{r.sport}</td>
                        <td className="mono">{r.total_norm.toFixed(1)}</td>
                        <td className="mono">{r.peak_z?.toFixed(2) ?? "—"}</td>
                      </tr>
                    )),
                  )}
                </tbody>
              </table>
            </div>
            <dl>
              <div>
                <dt>Field dominance</dt>
                <dd>{meta.definition.fieldDominance}</dd>
              </div>
              <div>
                <dt>Dominance integral (untouchable)</dt>
                <dd>{meta.definition.integral}</dd>
              </div>
              {meta.definition.rate ? (
                <div>
                  <dt>Per-season rate</dt>
                  <dd>{meta.definition.rate}</dd>
                </div>
              ) : null}
              {meta.definition.peak5 ? (
                <div>
                  <dt>Peak 5</dt>
                  <dd>{meta.definition.peak5}</dd>
                </div>
              ) : null}
              <div>
                <dt>Shape correction & leave-one-out z</dt>
                <dd>{meta.definition.peak}</dd>
              </div>
              <div>
                <dt>Robust (MAD)</dt>
                <dd>{meta.definition.robust}</dd>
              </div>
            </dl>
            {meta.qualifiers && meta.qualifiers.length > 0 ? (
              <>
                <h4>Pool qualifiers</h4>
                <ul className="source-list">
                  {meta.qualifiers.map((q) => (
                    <li key={q.sport}>
                      <strong>{q.sport}:</strong> {q.rule}
                    </li>
                  ))}
                </ul>
              </>
            ) : null}
            <h4>Sources</h4>
            <ul className="source-list">
              {meta.sources.slice(0, 24).map((s) => (
                <li key={s}>{s}</li>
              ))}
            </ul>
          </div>
        </details>
      </div>
    </div>
  );
}
