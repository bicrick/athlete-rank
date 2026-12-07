import type {
  AthleteDetail,
  AthleteIndexRow,
  MetaFile,
  PeakRow,
  RaceSeries,
  RankingsFile,
  StreamCatalogItem,
  StreamFile,
} from "./types";

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`Failed to load ${path}`);
  return res.json() as Promise<T>;
}

export const loadRankings = () => getJson<RankingsFile>("/data/rankings.json");
export const loadPeaks = () => getJson<{ primary: PeakRow[] }>("/data/peaks.json");
export const loadRace = () => getJson<{ series: RaceSeries[] }>("/data/race.json");
export const loadStreamsCatalog = () =>
  getJson<{ streams: StreamCatalogItem[] }>("/data/streams.json");
export const loadStream = (slug: string) =>
  getJson<StreamFile>(`/data/streams/${slug}.json`);
export const loadMeta = () => getJson<MetaFile>("/data/meta.json");
export const loadAthleteIndex = () =>
  getJson<{ athletes: AthleteIndexRow[] }>("/data/athlete-index.json");
export const loadAthlete = (file: string) =>
  getJson<AthleteDetail>(`/data/athletes/${file}.json`);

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
    Cricket: "var(--sport-cricket)",
    "Track (M)": "var(--sport-track)",
    "Track (W)": "var(--sport-track-w)",
  };
  return map[sport] ?? "var(--ink)";
}
