import type { MetaFile } from "../lib/types";
import { GapDemo } from "./GapDemo";

/** Real margins from season_leader_margins.csv for Babe Ruth's #1 seasons. */
const RUTH_SEASONS: { y: number; margin: number; note: string }[] = [
  { y: 1916, margin: 0.06, note: "Pitching AL — barely edged Eddie Cicotte" },
  { y: 1919, margin: 1.8, note: "Batting AL — past Ty Cobb" },
  { y: 1920, margin: 2.12, note: "Past George Sisler" },
  { y: 1921, margin: 2.32, note: "His biggest OPS+ gap of the early peak" },
  { y: 1922, margin: 0.14, note: "Narrow win over Tris Speaker" },
  { y: 1923, margin: 1.06, note: "Past Harry Heilmann" },
  { y: 1924, margin: 2.54, note: "Career-best #1 margin (Heilmann again)" },
  { y: 1926, margin: 2.45, note: "Nearly as large, over Goose Goslin" },
  { y: 1927, margin: 0.14, note: "Photo finish with Lou Gehrig" },
  { y: 1928, margin: 0.45, note: "Again over Gehrig" },
  { y: 1929, margin: 0.86, note: "Past Jimmie Foxx" },
  { y: 1930, margin: 0.24, note: "Gehrig close behind" },
  { y: 1931, margin: 0.71, note: "Still clear of Gehrig" },
  { y: 1932, margin: 0.03, note: "Last title — Foxx by a whisker" },
];

const RUTH_TOTAL = RUTH_SEASONS.reduce((a, r) => a + r.margin, 0);

export function Methods({ meta }: { meta: MetaFile }) {
  return (
    <section className="section" id="methods">
      <h2 className="section__title">How the scoring works</h2>
      <p className="section__lede">
        You can think of every number on this site as an answer to one question:{" "}
        <em>how far ahead of the pack was this athlete, in a unit that travels across sports?</em>{" "}
        Here is that idea in plain language. The formulas sit in a fold-out at the bottom for anyone
        who wants them.
      </p>

      <div className="methods">
        <article className="panel explain">
          <h3>One season: how many “typical gaps” above the field?</h3>
          <p>
            Imagine lining up every qualified player in a league-year on a number line by how good
            their season was. Most of them bunch together. The width of that bunch — the everyday
            spread from a slightly-below-average year to a slightly-above-average one — is our
            yardstick. Statisticians call it a standard deviation; we just call it a{" "}
            <strong>typical gap</strong>.
          </p>
          <p>
            An athlete’s single-season score asks: starting from everyone else, how many of those
            typical gaps above the pack are they? A 2 means “clearly better than the usual standout.”
            A season around 5 is the sports equivalent of a 7&apos;6&quot; person walking into a room
            full of average-height adults — the rest of the distribution simply does not prepare you
            for that height.
          </p>
          <p>
            We leave the star out of the yardstick on purpose. If you include a freak in the average
            and the spread, they inflate the measuring stick and then look less freakish against it.
            By comparing each athlete only to the others, a Barry Bonds 2004 or Pedro Martinez 2000
            can still show up as absurd.
          </p>
          <GapDemo />
        </article>

        <article className="panel explain">
          <h3>Why we adjust for field size</h3>
          <p>
            In a 30-player league, someone will lead almost every year. In a 300-player pool, the
            luckiest extreme tends to sit farther out — not because they are more transcendent, but
            because you rolled the dice more times. Our <strong>pool-adjusted</strong> peak score
            asks: given how many players there were, how surprising is this lead? Roughly speaking,{" "}
            <strong>0 means an ordinary league leader</strong> for a field that size; higher means
            the lead still looks shocking after you allow for “someone had to finish first.”
          </p>
        </article>

        <article className="panel explain">
          <h3>The dominance integral: banking the lead over #2</h3>
          <p>
            You can think of our career score as a running bank account that only pays on nights you
            finish first. Each season at #1, we measure your lead over the runner-up in those same
            typical gaps, and you bank that amount. Add every deposit across a career and you get the{" "}
            <strong>dominance integral</strong> — literally the area under the gap between you and
            second place, year after year.
          </p>
          <p>
            Babe Ruth finished #1 in fourteen seasons. His banked margins (from the analysis CSV,
            not rounded storytelling) were:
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
                {RUTH_SEASONS.map((r) => (
                  <tr key={r.y}>
                    <td className="mono">{r.y}</td>
                    <td className="mono">{r.margin.toFixed(2)}</td>
                    <td>{r.note}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="ruth-sum mono">
              {RUTH_SEASONS.map((r) => r.margin.toFixed(2)).join(" + ")} ={" "}
              <strong>{RUTH_TOTAL.toFixed(2)}</strong>
            </p>
            <p>
              That <strong>14.92</strong> is the raw integral on the hero ladder: fourteen title
              seasons, mostly batting, with a few near-ties (1927, 1932) and a handful of enormous
              gaps (1921, 1924, 1926) that do most of the heavy lifting.
            </p>
          </div>
        </article>

        <article className="panel explain">
          <h3>Per-sport normalized: a “normal” title is worth 1 everywhere</h3>
          <p>
            You can think of our normalized score as rewriting every championship in the currency of
            that sport’s usual winning margin. We divide each season’s banked gap by the average #1
            margin in that sport. A perfectly ordinary title becomes about <strong>1.0</strong> —
            whether you play baseball or run the 100 meters.
          </p>
          <p>
            Why bother? Track leaders often win by tiny fractions of a second, so their raw gaps look
            small even when they owned the event. Cricket and some team-sport seasons swing wider.
            Without normalizing, baseball’s long history of #1 slots and track’s tight races talk past
            each other. Flip the ranking toggle to “per-sport normalized” and Wayne Gretzky and Usain
            Bolt climb into the top five — same careers, fairer units.
          </p>
          <p>
            <strong>Robust version, in one line:</strong> same idea, but we measure the field’s
            spread with a “ignore the weird tails” ruler (median absolute deviation) so one quirky
            season in the pack cannot stretch the yardstick.
          </p>
        </article>

        <article className="panel explain">
          <h3>What the data does — and does not — cover</h3>
          <ul className="caveat-list">
            <li>
              <strong>Start dates differ.</strong> Baseball from 1901, hockey from 1918, NBA from
              about 1950, tennis Elo from 1970, NFL from 1999, track season-bests 2001–2023, golf
              scoring average from 2010 (so Tiger Woods’s peak is largely outside the golf window),
              and soccer Big-5 G+A/90 from 2012–13.
            </li>
            <li>
              <strong>Baseball has more #1 slots</strong> across a century-plus of AL/NL batting and
              pitching — the raw integral loves long MLB careers; use normalization when comparing
              across sports.
            </li>
            <li>
              <strong>No swimming or field events</strong> in the track set; tennis Elo is year-end
              and does not decay the way some ranking systems punish inactivity.
            </li>
            <li>
              <strong>Doping-era marks</strong> and park/era quirks are still in the historical
              record we score — the method measures distance from contemporaries, not a moral filter.
            </li>
            <li>
              OPS+ rebuilt from Lahman can differ slightly from Baseball-Reference’s published OPS+.
            </li>
          </ul>
          <p className="muted">
            Peak single seasons (pool-adjusted): Bonds 2004, Pedro 2000, Judge 2025, Ruth 1921.
            Bradman stays near the top across alternate ways of scoring a peak.
          </p>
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
                <dt>Per-sport normalized</dt>
                <dd>{meta.definition.normalized}</dd>
              </div>
              <div>
                <dt>Robust (MAD)</dt>
                <dd>{meta.definition.robust}</dd>
              </div>
            </dl>
            <h4>Coverage table</h4>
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
            <h4>Sources</h4>
            <ul className="source-list">
              {meta.sources.map((s) => (
                <li key={s}>{s}</li>
              ))}
            </ul>
          </div>
        </details>
      </div>
    </section>
  );
}
