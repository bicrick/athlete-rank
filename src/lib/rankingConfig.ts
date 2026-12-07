import type { MethodKey, RankingAthlete, RankingsFile } from "./types";

/**
 * Ranking schema adapter for essay slots.
 * Headline = field dominance (v4). Untouchable = gap-over-#2 integral.
 * v5 will add per-season and peak-window athlete lists / method keys.
 */
export type EssayRankKind = "headline" | "untouchable";

/** Primary ranking lens — Career today; Per season / Peak 5 when v5 ships. */
export type RankingViewId = "career" | "per_season" | "peak_5";

export interface RankMethodOption {
  key: MethodKey | string;
  label: string;
  unit: string;
}

export interface RankingViewOption {
  id: RankingViewId;
  label: string;
  /** False until the data bundle provides that lens. */
  available: boolean;
  methods: RankMethodOption[];
  /** Optional alternate athlete list on RankingsFile (v5). */
  athletesKey?: "athletes" | "perSeasonAthletes" | "peakAthletes";
  defaultKey?: string;
}

export function headlineMethods(data: RankingsFile): RankMethodOption[] {
  if (data.fieldDominanceMethods?.length) {
    return data.fieldDominanceMethods;
  }
  return [
    {
      key: "total_norm",
      label: "Per-sport normalized",
      unit: "typical #1-calibre seasons",
    },
    {
      key: "total",
      label: "Raw field dominance",
      unit: "sum max(0, z − threshold)",
    },
  ];
}

export function untouchableMethods(data: RankingsFile): RankMethodOption[] {
  return (
    data.methods?.filter((m) =>
      ["total", "total_norm", "total_robust", "total_robust_norm"].includes(m.key),
    ) ?? []
  );
}

/** Build Career / Per season / Peak 5 controls; unavailable views stay visible but disabled. */
export function headlineViews(data: RankingsFile): RankingViewOption[] {
  const careerMethods =
    data.rankingViews?.career?.methods ?? headlineMethods(data);
  const perSeason = data.rankingViews?.per_season;
  const peak5 = data.rankingViews?.peak_5;

  return [
    {
      id: "career",
      label: "Career total",
      available: true,
      methods: careerMethods,
      athletesKey: "athletes",
      defaultKey: data.fieldDominanceDefault ?? data.defaultMethod ?? "total_norm",
    },
    {
      id: "per_season",
      label: "Per season",
      available: Boolean(perSeason?.available && perSeason.methods?.length),
      methods: perSeason?.methods ?? [
        {
          key: "per_season_norm",
          label: "Dominance per season (coming)",
          unit: "pending v5",
        },
      ],
      athletesKey: "perSeasonAthletes",
      defaultKey: perSeason?.defaultKey,
    },
    {
      id: "peak_5",
      label: "Peak 5",
      available: Boolean(peak5?.available && peak5.methods?.length),
      methods: peak5?.methods ?? [
        {
          key: "peak5_norm",
          label: "Best five seasons (coming)",
          unit: "pending v5",
        },
      ],
      athletesKey: "peakAthletes",
      defaultKey: peak5?.defaultKey,
    },
  ];
}

export function athletesFor(
  data: RankingsFile,
  kind: EssayRankKind,
  view?: RankingViewId,
): RankingAthlete[] {
  if (kind === "untouchable" && data.untouchableAthletes?.length) {
    return data.untouchableAthletes;
  }
  if (kind === "headline" && view === "per_season" && data.perSeasonAthletes?.length) {
    return data.perSeasonAthletes;
  }
  if (kind === "headline" && view === "peak_5" && data.peakAthletes?.length) {
    return data.peakAthletes;
  }
  return data.athletes;
}

export function scoreOf(athlete: RankingAthlete, key: string): number {
  const v = (athlete as unknown as Record<string, unknown>)[key];
  return typeof v === "number" ? v : 0;
}

export function sortAthletes(athletes: RankingAthlete[], key: string): RankingAthlete[] {
  return [...athletes].sort((a, b) => scoreOf(b, key) - scoreOf(a, key));
}

export function defaultHeadlineKey(data: RankingsFile): string {
  if (data.fieldDominanceDefault) return data.fieldDominanceDefault;
  return data.defaultMethod ?? "total_norm";
}

export function thresholdOf(data: RankingsFile): number {
  return data.fieldDominanceThreshold ?? 1.5;
}
