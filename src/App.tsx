import { useEffect, useState } from "react";
import { AthleteDetailView } from "./components/AthleteDetail";
import { Hero } from "./components/Hero";
import { Methods } from "./components/Methods";
import { NumberLines } from "./components/NumberLines";
import { RaceChart } from "./components/RaceChart";
import { Rankings } from "./components/Rankings";
import {
  loadAthleteIndex,
  loadMeta,
  loadPeaks,
  loadRace,
  loadRankings,
  loadStreamsCatalog,
} from "./lib/data";
import type {
  AthleteIndexRow,
  MetaFile,
  PeakRow,
  RaceSeries,
  RankingsFile,
  StreamCatalogItem,
} from "./lib/types";

export default function App() {
  const [rankings, setRankings] = useState<RankingsFile | null>(null);
  const [peaks, setPeaks] = useState<PeakRow[]>([]);
  const [race, setRace] = useState<RaceSeries[]>([]);
  const [streams, setStreams] = useState<StreamCatalogItem[]>([]);
  const [meta, setMeta] = useState<MetaFile | null>(null);
  const [athleteIndex, setAthleteIndex] = useState<AthleteIndexRow[]>([]);
  const [focus, setFocus] = useState<{ name?: string; id?: string }>({});
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      loadRankings(),
      loadPeaks(),
      loadRace(),
      loadStreamsCatalog(),
      loadMeta(),
      loadAthleteIndex(),
    ])
      .then(([r, p, raceFile, s, m, a]) => {
        setRankings(r);
        setPeaks(p.primary);
        setRace(raceFile.series);
        setStreams(s.streams);
        setMeta(m);
        setAthleteIndex(a.athletes);
      })
      .catch((e: Error) => setError(e.message));
  }, []);

  const onSelectAthlete = (name: string, id?: string) => {
    setFocus({ name, id });
    document.getElementById("athlete")?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  if (error) {
    return (
      <div className="section">
        <h1>Could not load data</h1>
        <p>{error}</p>
      </div>
    );
  }

  if (!rankings || !meta) {
    return (
      <div className="section">
        <p className="muted">Loading analysis…</p>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <nav className="site-nav" aria-label="Primary">
        <a className="site-nav__brand" href="#top">
          Dominance by the Numbers
        </a>
        <ul className="site-nav__links">
          <li>
            <a href="#rankings">Rankings</a>
          </li>
          <li>
            <a href="#lines">Number lines</a>
          </li>
          <li>
            <a href="#race">Race</a>
          </li>
          <li>
            <a href="#athlete">Athletes</a>
          </li>
          <li>
            <a href="#methods">Methods</a>
          </li>
        </ul>
      </nav>

      <Hero meta={meta} />
      <Rankings data={rankings} peaks={peaks} onSelectAthlete={onSelectAthlete} />
      {!!streams.length && (
        <NumberLines catalog={streams} onSelectAthlete={onSelectAthlete} />
      )}
      {!!race.length && <RaceChart series={race} />}
      {!!athleteIndex.length && (
        <AthleteDetailView
          index={athleteIndex}
          focusName={focus.name}
          focusId={focus.id}
        />
      )}
      <Methods meta={meta} />

      <footer className="site-footer">
        <div>
          Precomputed from the athlete-rank analysis CSVs. Static build — no server required.{" "}
          Numbers on the hero ladder match the raw dominance integral (Babe Ruth 14.92 … Messi 6.11).
        </div>
      </footer>
    </div>
  );
}
