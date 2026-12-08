import { lazy, Suspense, useEffect, useState } from "react";
import { Figure } from "./components/essay/Figure";
import { RankingTable } from "./components/essay/RankingTable";
import { LazyMount } from "./components/LazyMount";
import { Methods } from "./components/Methods";
import {
  loadAthleteIndex,
  loadCoverage,
  loadMeta,
  loadRace,
  loadRankings,
  loadStreamsCatalog,
} from "./lib/data";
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

function formatNameList(preferred: string[], available: string[]) {
  const set = new Set(available);
  const names = preferred.filter((n) => set.has(n));
  return (names.length ? names : available).join(", ");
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
      Promise.all([loadStreamsCatalog(), loadRace(), loadAthleteIndex(), loadCoverage()])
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

  const thr = meta.threshold ?? rankings.fieldDominanceThreshold ?? 1.5;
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
              <a href="#robustness">Robustness</a>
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
          How far above a sport’s field did an athlete stand, season after season — in units that
          travel across sports?
        </p>
        <p className="byline">
          Analysis essay · {sportCount} sports · {athleteCount.toLocaleString()} scored careers ·
          field dominance at {thr} SD
        </p>
      </header>

      <section className="essay-section" id="question">
        <h2>The question</h2>
        <p>
          Most “greatest ever” arguments collapse into taste. This project asks a narrower question
          that data can answer: how far above their own field was this athlete, in the seasons that
          mattered?
        </p>
        <p>
          The headline answer is <strong>field dominance</strong>: each season, credit how far above{" "}
          {thr} standard deviations an athlete stood versus everyone else (leave-one-out), then sum
          that surplus over a career and re-scale by sport so a typical #1-calibre year is about 1.0
          everywhere. The older gap-over-#2 integral remains as a secondary view for seasons finished
          first.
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
          Field dominance keeps only the part of that lead above {thr} SD and adds those surplus
          units across <em>all</em> qualified seasons — one best-z season per sport group per year —
          then divides by each sport’s typical #1 excess.
        </p>
      </section>

      <Methods meta={meta} />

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
              On normalized career field dominance (threshold {thr}), {topName} leads at{" "}
              <span className="mono">{topScore.toFixed(1)}</span>
              {topYears != null ? (
                <>
                  {" "}
                  across <span className="mono">{topYears}</span> contributing seasons
                </>
              ) : null}
              . Switch among Career total, Per season (min five qualified seasons), and Peak 5 —
              each answers a different shape of dominance.
            </>
          ) : (
            <>The ranking table loads from the field-dominance export.</>
          )}
        </p>
      </section>

      <Figure
        n={2}
        caption="Ranking by field dominance. Career total is the default; Per season and Peak 5 re-sort the same measure. Tap a name to open the athlete explorer."
      >
        <RankingTable data={rankings} kind="headline" onSelect={onSelectAthlete} />
      </Figure>

      {meta.robustness ? (
        <section className="essay-section" id="robustness">
          <h2>How robust is this?</h2>
          <p>
            Across {meta.robustness.scenarioCount} rule variations — tighter and looser
            playing-time gates, nearby thresholds, and alternate rate guards — the career top 20
            barely moves
            {meta.robustness.medianKendallTauTop20 != null ? (
              <>
                {" "}
                (median Kendall tau{" "}
                <span className="mono">{meta.robustness.medianKendallTauTop20.toFixed(2)}</span>)
              </>
            ) : null}
            .
          </p>
          <ul className="stability-list">
            <li>
              <strong>Rock-solid:</strong>{" "}
              {formatNameList(
                ["Babe Ruth", "Garry Kasparov", "Wayne Gretzky", "Rogers Hornsby", "Lionel Messi"],
                meta.robustness.rockSolid,
              )}
              .
            </li>
            <li>
              <strong>Fragile, depending on playing-time rules:</strong>{" "}
              {formatNameList(
                [
                  "Barry Bonds",
                  "Ted Williams",
                  "Ty Cobb",
                  "Serena Williams",
                  "Mario Lemieux",
                ],
                meta.robustness.fragile,
              )}
              .
            </li>
          </ul>
          <p className="muted">
            Stability badges on the career table mark the same audit for athletes who sit in the
            baseline top 20.
          </p>
        </section>
      ) : null}

      <section className="essay-section" id="untouchable">
        <h2>The most untouchable</h2>
        <p>
          Here is the older career score: sum, over seasons finished #1, of the lead over second
          place in leave-one-out field standard deviations — and the per-sport normalized version of
          the same idea. Use it when you care about separation from the runner-up, not clearance of
          the whole pack.
        </p>
      </section>

      <Figure
        n={3}
        caption="Gap-over-#2 integral (untouchable). Same controls, athletes limited to seasons banked at #1."
      >
        <RankingTable data={rankings} kind="untouchable" onSelect={onSelectAthlete} limit={25} />
      </Figure>

      <LazyMount>
        {heavyReady && race.length > 0 && (
          <Figure
            n={4}
            caption="Cumulative normalized field dominance over calendar time. Play or scrub; toggle careers in the legend."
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
          a few overlays, and read season-by-season field position — including the excess above{" "}
          {thr} SD that feeds the headline total.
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
        Precomputed from open sports archives. Headline ranking is normalized field dominance at
        threshold {thr}.
      </footer>
    </article>
  );
}
