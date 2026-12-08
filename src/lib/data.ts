import type {
  AthleteDetail,
  AthleteIndexRow,
  CoverageFile,
  MetaFile,
  PeakRow,
  RaceSeries,
  RankingsFile,
  StreamCatalogItem,
  StreamFile,
} from "./types";

const baseUrl = import.meta.env.BASE_URL || "/";

function dataUrl(path: string): string {
  const clean = path.replace(/^\//, "");
  return `${baseUrl}${clean}`;
}

async function getJson<T>(path: string): Promise<T> {
  const url = dataUrl(path);
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Failed to load ${url}`);
  return res.json() as Promise<T>;
}

export const loadRankings = () => getJson<RankingsFile>("data/rankings.json");
export const loadPeaks = () => getJson<{ primary: PeakRow[] }>("data/peaks.json");
export const loadRace = () => getJson<{ series: RaceSeries[] }>("data/race.json");
export const loadStreamsCatalog = () =>
  getJson<{ streams: StreamCatalogItem[] }>("data/streams.json");
export const loadStream = (slug: string) =>
  getJson<StreamFile>(`data/streams/${slug}.json`);
export const loadMeta = () => getJson<MetaFile>("data/meta.json");
export const loadAthleteIndex = () =>
  getJson<{ athletes: AthleteIndexRow[] }>("data/athlete-index.json");
export const loadAthlete = (file: string) =>
  getJson<AthleteDetail>(`data/athletes/${file}.json`);
export const loadCoverage = () => getJson<CoverageFile>("data/coverage.json");

export function sportColor(sport: string): string {
  const map: Record<string, string> = {
    Baseball: "var(--sport-baseball)",
    Basketball: "var(--sport-basketball)",
    Hockey: "var(--sport-hockey)",
    Soccer: "var(--sport-soccer)",
    NFL: "var(--sport-nfl)",
    "Tennis (M)": "var(--sport-tennis)",
    "Tennis (W)": "var(--sport-tennis-w)",
    Golf: "var(--sport-golf)",
    "Golf (LPGA)": "var(--sport-golf)",
    Cricket: "var(--sport-cricket)",
    "Track (M)": "var(--sport-track)",
    "Track (W)": "var(--sport-track-w)",
    "Athletics (M)": "var(--sport-athletics)",
    "Athletics (W)": "var(--sport-athletics-w)",
    Chess: "var(--sport-chess)",
    F1: "var(--sport-f1)",
    WNBA: "var(--sport-wnba)",
  };
  return map[sport] ?? "var(--ink)";
}
