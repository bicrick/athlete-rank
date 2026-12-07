import { lazy, Suspense, useEffect, useState } from "react";
import { Figure } from "./components/essay/Figure";
import { RankingTable } from "./components/essay/RankingTable";
import { LazyMount } from "./components/LazyMount";
import { Methods } from "./components/Methods";
import { loadCoverage, loadMeta, loadRace, loadRankings, loadStreamsCatalog, loadAthleteIndex } from "./lib/data";
import type {
  AthleteIndexRow,
  CoverageFile,
  MetaFile,
  RaceSeries,
  RankingsFile,
  StreamCatalogItem,
} from "./lib/types";

const NumberLines = lazy(() =>
  import("./components/NumberLines").then((m) => ({ default: m.NumberLines })),
);
const RaceChart = lazy(() =>
  import("./components/RaceChart").then((m) => ({ default: m.RaceChart })),
);
const AthleteDetailView = lazy(() =>
  import("./components/AthleteDetail").then((m) => ({ default: m.AthleteDetailView })),
);
const Coverage = lazy(() =>
  import("./components/Coverage").then((m) => ({ default: m.Coverage })),
);

function FigureFallback() {
  return <p className="muted figure-loading">Loading figure…</p>;
}

export default function App() {
  const [rankings, setRankings] = useState<RankingsFile | null>(null);
  const [meta, setMeta] = useState<MetaFile | null>(null);
  const [race, setRace] = useState<RaceSeries[]>([]);
  const [streams, setStreams] = useState<StreamCatalogItem[]>([]);
  const [coverage, setCoverage] = useState<CoverageFile | null>(null);
  const [athleteIndex, setAthleteIndex] = useState<AthleteIndexRow[]>([]);
  const [focus, setFocus] = useState<{ name?: string; id?: string }>({});
  const [error, setError] = useState<string | null>(null);
  const [heavyReady, setHeavyReady] = useState(false);

  useEffect(() => {
    Promise.all([loadRankings(), loadMeta()])
      .then(([r, m]) => {
        setRankings(r);
        setMeta(m);
      })
      .catch((e: Error) => setError(e.message));
  }, []);

  useEffect(() => {
    if (!rankings || !meta) return;
    let cancelled = false;
    const loadHeavy = () => {
      Promise.all([
        loadStreamsCatalog(),
        loadRace(),
        loadAthleteIndex(),
        loadCoverage(),
      ])
        .then(([s, raceFile, a, cov]) => {
          if (cancelled) return;
          setStreams(s.streams);
          setRace(raceFile.series);
          setAthleteIndex(a.athletes);
          setCoverage(cov);
          setHeavyReady(true);
        })
        .catch((e: Error) => {
          if (!cancelled) setError(e.message);
        });
    };
    const ric = (window as Window & { requestIdleCallback?: (cb: () => void) => number })
      .requestIdleCallback;
    if (ric) {
      const id = ric(loadHeavy);
      return () => {
        cancelled = true;
        (window as Window & { cancelIdleCallback?: (id: number) => void }).cancelIdleCallback?.(id);
      };
    }
    const t = window.setTimeout(loadHeavy, 120);
    return () => {
      cancelled = true;
      window.clearTimeout(t);
    };
  }, [rankings, meta]);

  const onSelectAthlete = (name: string, id?: string) => {
    setFocus({ name, id });
    document.getElementById("athlete")?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  if (error) {
    return (
      <div className="essay-section">
        <h1>Could not load data</h1>
        <p>{error}</p>
      </div>
    );
  }

  if (!rankings || !meta) {
    return (
      <div className="essay-section">
        <p className="muted">Loading analysis…</p>
      </div>
    );
  }

  const topNorm = meta.headline.integralTop;
  const topName = topNorm[0]?.[0];
  const topScore = topNorm[0]?.[1];
  const topYears = topNorm[0]?.[2];
  const athleteCount = rankings.athletes.length;
  const sportCount = rankings.sports.length;

  return (
    <article className="essay" id="top">
      <nav className="essay-nav" aria-label="Sections">
        <div className="essay-nav__inner">
          <a className="essay-nav__brand" href="#top">
            Field dominance
          </a>
          <ul className="essay-nav__links">
            <li>
              <a href="#question">The question</a>
            </li>
            <li>
              <a href="#measure">How we measure it</a>
            </li>
            <li>
              <a href="#ranking">The ranking</a>
            </li>
            <li>
              <a href="#two-greats">Two greats</a>
            </li>
            <li>
              <a href="#untouchable">Untouchable</a>
            </li>
            <li>
              <a href="#missing">What’s missing</a>
            </li>
          </ul>
        </div>
      </nav>

      <header className="essay-header reveal">
        <h1>{meta.title}</h1>
        <p className="dek">
          An essay on measuring how far above a sport’s field an athlete stood — not how far ahead
          of whoever finished second.
        </p>
        <p className="byline">
          Analysis essay · {sportCount} sports · {athleteCount.toLocaleString()} scored careers ·
          data bundle v3 (field-dominance swap ready)
        </p>
      </header>

      <section className="essay-section" id="question">
        <h2>The question</h2>
        <p>
          Most “greatest ever” arguments collapse into taste. This project asks a narrower question
          that data can answer: in the seasons that mattered, how far above their own field was this
          athlete?
        </p>
        <p>
          Comparing someone to second place sounds fair until two giants share an era. If Michael
          Jordan and a peer of equal height both finish seasons miles clear of the pack, scoring
          only the gap between them treats their brilliance as a wash. Rivalry should not cancel
          greatness.
        </p>
        <blockquote className="pullquote">
          Two Michael Jordans at once shouldn’t cancel out.
          <cite>The motivation for field dominance</cite>
        </blockquote>
        <p>
          So the headline metric is shifting. Instead of banking only the lead over #2 in seasons
          finished first, we credit every season an athlete clears a high bar against the whole
          field — how far above two standard deviations they stood, leave-one-out — and sum that
          surplus across a career. Until the v4 field-dominance files land, the interactive ranking
          below uses the current per-sport normalized ladder as a stand-in, with the old gap
          integral preserved as a secondary section.
        </p>
      </section>

      <section className="essay-section" id="measure">
        <h2>How we measure it</h2>
        <p>
          You can think of our score as translating every season onto a shared ruler: how many
          “typical gaps” above the rest of the field was this athlete? The yardstick is the spread
          of everyone else that year. We leave the star out of that calculation so they do not
          inflate the measuring stick and then look ordinary against it.
        </p>
        <p>
          Field dominance, in plain language, keeps only the part of that lead that sits above a
          high threshold — two standard deviations clear of the pack — and adds those surplus units
          across <em>all</em> seasons, not just seasons at #1. A per-sport normalized version keeps
          truncated top pools (chess’s top 100, for example) from drowning out other sports.
        </p>
      </section>

      <Methods meta={meta} embedded />

      <LazyMount>
        {heavyReady && streams.length > 0 && (
          <Figure
            n={1}
            caption="Per-season number lines. Each row is one year on a shared scale; gold is the leader, cinder is second, and the red bar marks the gap over #2 that the older integral banks."
          >
            <Suspense fallback={<FigureFallback />}>
              <NumberLines catalog={streams} onSelectAthlete={onSelectAthlete} embedded />
            </Suspense>
          </Figure>
        )}
      </LazyMount>

      <section className="essay-section" id="ranking">
        <h2>The ranking</h2>
        <p>
          {topName != null && topScore != null ? (
            <>
              On the interim headline ladder (per-sport normalized gap integral), {topName} leads at{" "}
              <span className="mono">{topScore.toFixed(1)}</span>
              {topYears != null ? (
                <>
                  {" "}
                  across <span className="mono">{topYears}</span> seasons at #1
                </>
              ) : null}
              . That table will swap to field-dominance totals —{" "}
              <span className="mono">sum max(0, z − 2)</span> over all seasons, plus a per-sport
              normalized twin — when the v4 bundle arrives. Numbers below are loaded from data, not
              hard-coded into the prose.
            </>
          ) : (
            <>
              The headline table loads from the rankings export. When field-dominance files ship, this
              slot swaps without rewriting the essay shell.
            </>
          )}
        </p>
        <p className="interim-note">
          Interim headline uses <span className="mono">{meta.headlineMetric ?? "total_norm"}</span>.{" "}
          {meta.headline.normNote}
        </p>
      </section>

      <Figure
        n={2}
        caption="Headline ranking. Toggle scoring and sport; tap a name to open the athlete explorer below. Designed to accept field-dominance method keys from the next data bundle."
      >
        <RankingTable data={rankings} kind="headline" onSelect={onSelectAthlete} />
      </Figure>

      <section className="essay-section" id="two-greats">
        <h2>Two greats at once</h2>
        <p>
          The gap-over-second-place integral answers a different question: how untouchable was the
          champion relative to the nearest rival? That is interesting — and it is still in the data
          — but it punishes eras with two outliers. Field dominance asks whether each athlete cleared
          the field, not whether they cleared each other.
        </p>
        <p>
          Scrub the number lines above for seasons where the gold and cinder dots both sit far to
          the right of zero. Those are the years the older metric under-credits: both athletes were
          historically good; only one banked a large deposit.
        </p>
      </section>

      <section className="essay-section" id="untouchable">
        <h2>The most untouchable</h2>
        <p>
          Here is the older career score: sum, over seasons finished #1, of the lead over second
          place in leave-one-out field standard deviations — and the per-sport normalized version of
          the same idea. Use it when you care about separation from the runner-up, not clearance of
          the whole pack.
        </p>
        {meta.headline.rawNote ? <p className="muted">{meta.headline.rawNote}</p> : null}
      </section>

      <Figure
        n={3}
        caption="Gap-over-#2 integral (untouchable). Same athlete list, methods limited to the classical dominance totals."
      >
        <RankingTable data={rankings} kind="untouchable" onSelect={onSelectAthlete} limit={25} />
      </Figure>

      <LazyMount>
        {heavyReady && race.length > 0 && (
          <Figure
            n={4}
            caption="Cumulative gap integral over calendar time. Play or scrub; toggle careers in the legend. This figure tracks the untouchable metric as it stacks season by season."
          >
            <Suspense fallback={<FigureFallback />}>
              <RaceChart series={race} embedded />
            </Suspense>
          </Figure>
        )}
      </LazyMount>

      <section className="essay-section" id="athlete-copy">
        <h2>Follow one career</h2>
        <p>
          The explorer below is a figure, not a dashboard: open any athlete from the tables, compare
          a few overlays, and read season-by-season field position on the same ruler.
        </p>
      </section>

      <LazyMount>
        {heavyReady && athleteIndex.length > 0 && (
          <Figure
            n={5}
            caption="Athlete explorer. Search the detail index, open a career, and long-press others to overlay cumulative paths."
          >
            <Suspense fallback={<FigureFallback />}>
              <AthleteDetailView
                index={athleteIndex}
                focusName={focus.name}
                focusId={focus.id}
                embedded
              />
            </Suspense>
          </Figure>
        )}
      </LazyMount>

      <section className="essay-section" id="missing">
        <h2>What’s missing</h2>
        <p>
          Coverage is uneven by design: we score what we can source cleanly and leave gaps visible.
          The notes below come from the coverage export; nothing here is estimated to fill a blank.
        </p>
        <ul className="caveat-list">
          {meta.caveats.map((c) => (
            <li key={c}>{c}</li>
          ))}
        </ul>
      </section>

      <LazyMount>
        {heavyReady && coverage && (
          <Figure
            n={6}
            caption="Coverage ledger. Filter by sport, league, or source; toggle integral streams versus every ingested metric."
          >
            <Suspense fallback={<FigureFallback />}>
              <Coverage data={coverage} embedded />
            </Suspense>
          </Figure>
        )}
      </LazyMount>

      <footer className="essay-footer">
        Precomputed from the v3 athlete-rank site exports. Static build for GitHub Pages (
        <span className="mono">VITE_BASE=/athlete-rank/</span>). Headline ranking adapter is ready
        for field-dominance method keys in the next data bundle.
      </footer>
    </article>
  );
}
