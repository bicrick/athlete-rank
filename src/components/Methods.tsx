import type { MetaFile } from "../lib/types";
import { GapDemo } from "./GapDemo";

export function Methods({
  meta,
  embedded = false,
}: {
  meta: MetaFile;
  embedded?: boolean;
}) {
  const ruth = meta.ruthSeasons ?? [];
  const ruthTotal = meta.ruthTotal ?? ruth.reduce((a, r) => a + r.margin, 0);

  const body = (
    <>
      <div className="methods">
        <article className="panel explain">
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
          <GapDemo />
        </article>

        <article className="panel explain">
          <h3>Field dominance (the new headline)</h3>
          <p>
            You can think of field dominance as keeping only the part of a season that sits above a
            high bar. Each season earns{" "}
            <span className="mono">max(0, z − 2)</span> — how far above two standard deviations the
            athlete cleared the field — then we sum those surplus units over{" "}
            <em>all</em> seasons, not only seasons at #1. A per-sport normalized twin keeps truncated
            top pools from drowning other sports.
          </p>
          <p>
            That design is why two greats at once do not cancel: each is scored against the field,
            not against each other. The interactive ranking at the top of this essay is wired to
            swap onto those method keys as soon as the v4 files arrive.
          </p>
        </article>

        <article className="panel explain">
          <h3>Why we adjust for field size</h3>
          <p>
            In a bigger field someone will lead by more just by luck — you rolled the dice more
            times. Our <strong>pool-adjusted</strong> peak score asks how surprising the lead is
            given how many players there were. Roughly, <strong>0 means an ordinary league leader</strong>{" "}
            for that field size.
          </p>
          <p className="muted">{meta.headline.peakNote}</p>
        </article>

        <article className="panel explain">
          <h3>The older integral: banking the lead over #2</h3>
          <p>
            Each season you finish #1, measure the lead over the runner-up in those typical gaps and
            bank it. Add every deposit across a career and you get the{" "}
            <strong>dominance integral</strong> — useful for “most untouchable,” unfair when two
            outliers share an era.
          </p>
          <p>
            Babe Ruth finished #1 in fourteen seasons in the current export. His banked raw margins
            sum to <strong className="mono">{ruthTotal.toFixed(2)}</strong>:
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
            {ruth.length > 0 && (
              <p className="muted mono" style={{ marginTop: "0.65rem" }}>
                sum = {ruthTotal.toFixed(2)} raw · see normalized ladder in the ranking figure
              </p>
            )}
          </div>
        </article>

        <article className="panel explain">
          <h3>Per-sport normalized (interim stand-in)</h3>
          <p>
            You can think of the normalized score as rewriting every championship in the currency of
            that sport’s usual winning margin. Divide each banked gap by the sport’s average #1
            margin; a perfectly ordinary title becomes about <strong>1.0</strong> everywhere.
          </p>
          <p>{meta.headline.normNote}</p>
          <p>
            <strong>Robust version, in one line:</strong> same idea with a “ignore the weird tails”
            ruler (median absolute deviation) so one quirky season cannot stretch the yardstick.
          </p>
          {meta.headline.rawNote ? <p className="muted">{meta.headline.rawNote}</p> : null}
        </article>

        <details className="panel stats-fold">
          <summary>For the stats-minded</summary>
          <div className="stats-fold__body">
            <dl>
              <div>
                <dt>Shape correction & leave-one-out z</dt>
                <dd>{meta.definition.peak}</dd>
              </div>
              <div>
                <dt>Dominance integral (untouchable)</dt>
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
                <dt>Field dominance (v4 headline)</dt>
                <dd>
                  Per season: max(0, z − 2) with leave-one-out field z; career total sums over all
                  seasons. Optional per-sport normalization mirrors the integral’s sport_normalizers
                  path.
                </dd>
              </div>
            </dl>
            <h4>Sources (from coverage export)</h4>
            <ul className="source-list">
              {meta.sources.slice(0, 24).map((s) => (
                <li key={s}>{s}</li>
              ))}
            </ul>
          </div>
        </details>
      </div>
    </>
  );

  if (embedded) return <div id="methods-body">{body}</div>;
  return (
    <section className="essay-section" id="methods">
      {body}
    </section>
  );
}
