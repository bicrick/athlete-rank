export type MethodKey =
  | "total"
  | "total_norm"
  | "total_robust"
  | "total_robust_norm";

export interface RankingAthlete {
  id: string;
  name: string;
  sport: string;
  family: string;
  years: number;
  first: number;
  last: number;
  total: number;
  mean: number;
  total_robust: number;
  total_norm: number;
  total_robust_norm: number;
  streams: string;
}

export interface RankingsFile {
  defaultMethod?: MethodKey;
  methods: { key: MethodKey; label: string; unit: string }[];
  athletes: RankingAthlete[];
  sports: string[];
  /** v4 field-dominance methods, when present */
  fieldDominanceDefault?: string;
  fieldDominanceMethods?: { key: string; label: string; unit: string }[];
  schemaVersion?: string;
}

export interface CoverageFile {
  rows: {
    sport: string;
    league: string;
    metric: string;
    years: string;
    first: number;
    last: number;
    seasons: number;
    athletes: number;
    median_pool: number | null;
    in_integral: boolean;
    source: string;
  }[];
  gaps: string[];
}

export interface PeakRow {
  name: string;
  sport: string;
  metric: string;
  season: string;
  league: string;
  value: number | null;
  N: number;
  z_adj: number;
  z: number;
  z_raw: number | null;
  z_robust: number | null;
  z_lead: number | null;
  z_raw_adj: number | null;
  z_robust_adj: number | null;
  ratio_next: number | null;
}

export interface StreamCatalogItem {
  slug: string;
  label: string;
  sport: string;
  metric: string;
  league: string | null;
  ymin: number;
  ymax: number;
  nYears: number;
}

export interface StreamDot {
  n: string;
  id: string;
  z: number;
  v: number;
  r: number;
}

export interface StreamYear {
  y: number;
  N: number;
  leader: string;
  runner: string | null;
  gap: number;
  dots: StreamDot[];
}

export interface StreamFile {
  slug: string;
  label: string;
  sport: string;
  metric: string;
  league: string | null;
  years: StreamYear[];
  ymin: number;
  ymax: number;
}

export interface RaceSeries {
  id: string;
  name: string;
  sport: string;
  total: number;
  pts: [number, number][];
}

export interface AthleteIndexRow {
  id: string;
  file: string;
  name: string;
  sport: string;
  total: number;
  years: number;
}

export interface AthleteDetail {
  id: string;
  name: string;
  sport: string;
  integral: RankingAthlete | null;
  seasons: {
    y: number;
    stream: string;
    slug: string;
    v: number;
    z: number;
    z_adj: number;
    rank: number;
    N: number;
    league?: string;
  }[];
  cum: [number, number][];
}

export interface MetaFile {
  title: string;
  headlineMetric?: string;
  definition: Record<string, string>;
  coverage: {
    s: string;
    m: string;
    yrs: string;
    seasons: number;
    rows: number;
    medN: number;
  }[];
  caveats: string[];
  sources: string[];
  headline: {
    integralTop: [string, number, number][];
    normNote: string;
    peakNote: string;
    rawNote?: string;
  };
  ruthTotal?: number;
  ruthSeasons?: { y: number; margin: number; note: string }[];
}
