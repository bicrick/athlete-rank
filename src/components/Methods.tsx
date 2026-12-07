import type { MetaFile } from "../lib/types";
import { GapDemo } from "./GapDemo";

export function Methods({ meta }: { meta: MetaFile }) {
  const ruth = meta.ruthSeasons ?? [];
  const ruthTotal = meta.ruthTotal ?? ruth.reduce((a, r) => a + r.margin, 0);

  return (
    <section className="section" id="methods">
      <h2 className="section__title">How the scoring works</h2>
      <p className="section__lede">
        You can think of every number on this site as an answer to one question:{" "}
        <em>how far ahead of the pack was this athlete, in a unit that travels across sports?</em>{" "}
        The headline ladder uses the per-sport normalized career total. Formulas sit in a fold-out
        at the bottom.
      </p>

      <div className="methods">
        <article className="panel explain">
          <h3>One season: how many “typical gaps” above the field?</h3>
          <p>
            Imagine lining up every qualified player in a league-year on a number line. Most bunch
            together. The width of that bunch — the everyday spread from a slightly-below-average
            year to a slightly-above-average one — is our yardstick. Statisticians call it a
            standard deviation; we just call it a <strong>typical gap</strong>.
          </p>
          <p>
            An athlete’s single-season score asks: starting from everyone else, how many of those
            typical gaps above the pack are they? A season around 5 is the sports equivalent of a
            7&apos;6&quot; person walking into a room of average-height adults.
          </p>
          <p>
            We leave the star out of the yardstick on purpose. If you include a freak in the average
            and the spread, they inflate the measuring stick and then look less freakish against it.
          </p>
          <GapDemo />
        </article>

        <article className="panel explain">
          <h3>Why we adjust for field size</h3>
          <p>
            In a bigger field someone will lead by more just by luck — you rolled the dice more
            times. Our <strong>pool-adjusted</strong> peak score asks how surprising the lead is
            given how many players there were. Roughly, <strong>0 means an ordinary league leader</strong>{" "}
            for that field size.
          </p>
        </article>

        <article className="panel explain">
          <h3>The dominance integral: banking the lead over #2</h3>
          <p>
            Each season you finish #1, we measure your lead over the runner-up in those typical gaps
            and you bank that amount. Add every deposit across a career and you get the{" "}
            <strong>dominance integral</strong> — the area under the gap between you and second place.
          </p>
          <p>
            Babe Ruth finished #1 in fourteen seasons. His banked raw margins in the current data
            (slightly rescaled from earlier exports as leagues and pools expanded) sum to{" "}
            <strong>{ruthTotal.toFixed(2)}</strong>:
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
            <p className="ruth-sum mono">
              sum = <strong>{ruthTotal.toFixed(2)}</strong> raw ·{" "}
              <strong>30.97</strong> after per-sport normalization (headline #1)
            </p>
          </div>
        </article>

        <article className="panel explain">
          <h3>Per-sport normalized — the headline score</h3>
          <p>
            You can think of our normalized score as rewriting every championship in the currency of
            that sport’s usual winning margin. Divide each banked gap by the sport’s average #1
            margin; a perfectly ordinary title becomes about <strong>1.0</strong> everywhere.
          </p>
          <p>
            That is the site default because raw margins are unfair when pools are truncated at the
            top. Chess rates the top 100 active FIDE players — typical leader margins sit near 0.8
            SD, versus ~0.2 in track — so Kasparov’s raw total (20.62) leads the world while his
            normalized rank is 5th. Normalization puts Ruth (31.0), Bonds, Hornsby, Gretzky,
            Kasparov, Bolt, Ted Williams, Serena, Tiger, and Pedro on a shared scale.
          </p>
          <p>
            <strong>Robust version, in one line:</strong> same idea with a “ignore the weird tails”
            ruler (median absolute deviation) so one quirky season cannot stretch the yardstick.
          </p>
        </article>

        <article className="panel explain">
          <h3>What the data covers now</h3>
          <ul className="caveat-list">
            <li>
              <strong>New / extended:</strong> chess FIDE 1970–2025, F1 1950–2025, WNBA 1997–2025,
              ABA & WHA, Negro major leagues and 19th-century baseball (1876+), golf from 1980 (Tiger
              has eight #1 seasons), NFL from 1970, soccer from 1992, tennis through 2025.
            </li>
            <li>
              <strong>Still missing:</strong> swimming; track field events; track outside 2001–2023;
              PGA 2009; LPGA; women’s chess.
            </li>
            <li>
              Baseball still has the most historical #1 slots; tennis Elo does not decay; doping-era
              marks remain in the record we score against contemporaries.
            </li>
          </ul>
          <p className="muted">{meta.headline.rawNote}</p>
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
                <dt>Dominance integral</dt>
                <dd>{meta.definition.integral}</dd>
              </div>
              <div>
                <dt>Per-sport normalized (headline)</dt>
                <dd>{meta.definition.normalized}</dd>
              </div>
              <div>
                <dt>Robust (MAD)</dt>
                <dd>{meta.definition.robust}</dd>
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
    </section>
  );
}
