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
  seasons_qualified?: number;
  career_span?: number | null;
  first: number;
  last: number;
  total: number;
  mean: number;
  total_robust: number;
  total_norm: number;
  total_robust_norm: number;
  mean_norm?: number | null;
  rate_qualified?: number | null;
  rate_qualified_norm?: number | null;
  peak5?: number | null;
  peak5_norm?: number | null;
  streams: string;
  rank_total?: number | null;
  rank_total_norm?: number | null;
  peak_season?: number | null;
  peak_z?: number | null;
  threshold?: number;
  stability?: "rock-solid" | "stable" | "fragile" | string | null;
}

export interface RankingViewSpec {
  available?: boolean;
  defaultKey?: string;
  blurb?: string;
  methods?: { key: string; label: string; unit: string }[];
}

export interface RankingsFile {
  schemaVersion?: string;
  defaultMethod?: MethodKey;
  methods: { key: MethodKey; label: string; unit: string }[];
  athletes: RankingAthlete[];
  /** v5: time-normalized / per-season dominance lists */
  perSeasonAthletes?: RankingAthlete[];
  /** v5: peak-window lists (best 3 / 5 / 10 keyed via methods) */
  peakAthletes?: RankingAthlete[];
  untouchableAthletes?: RankingAthlete[];
  sports: string[];
  fieldDominanceDefault?: string;
  fieldDominanceThreshold?: number;
  fieldDominanceMethods?: { key: string; label: string; unit: string }[];
  /** Optional v5 view descriptors for Career / Per season / Peak 5 */
  rankingViews?: {
    career?: RankingViewSpec;
    per_season?: RankingViewSpec;
    peak_5?: RankingViewSpec;
  };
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
  fieldDominance?: RankingAthlete | null;
  seasons: {
    y: number;
    stream: string;
    slug: string;
    v: number;
    z: number;
    z_adj: number;
    rank: number | null;
    N: number | null;
    league?: string;
    excess?: number | null;
    excess_norm?: number | null;
  }[];
  cum: [number, number][];
}

export interface RivalAthlete {
  name: string;
  sport: string;
  fdRank: number;
  fdNorm: number;
  integralRank: number | null;
  integralNorm: number | null;
}

export interface RivalPair {
  label: string;
  a: RivalAthlete;
  b: RivalAthlete;
}

export interface MetaFile {
  title: string;
  headlineMetric?: string;
  schemaVersion?: string;
  threshold?: number;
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
  rivals?: RivalPair[];
  sensitivity?: {
    threshold: number;
    rank: number;
    athlete: string;
    sport: string;
    total_norm: number;
    peak_z: number | null;
  }[];
  headline: {
    integralTop: [string, number, number][];
    rateTop?: [string, number | null, number | null][];
    peak5Top?: [string, number | null, number | null][];
    normNote: string;
    peakNote: string;
    rawNote?: string;
    untouchableNote?: string;
  };
  robustness?: {
    scenarioCount: number;
    medianKendallTauTop20: number | null;
    rockSolid: string[];
    fragile: string[];
    note?: string;
  };
  qualifiers?: { sport: string; rule: string }[];
  ruthTotal?: number;
  ruthFieldDominance?: number | null;
  ruthSeasons?: { y: number; margin: number; note: string }[];
}
