import type { MethodKey, RankingAthlete, RankingsFile } from "./types";

/**
 * Ranking schema adapter for essay slots.
 * Headline = field dominance. Untouchable = gap-over-#2 integral.
 * Career / Per season / Peak 5 come from the site rankingViews export.
 */
export type EssayRankKind = "headline" | "untouchable";

export type RankingViewId = "career" | "per_season" | "peak_5";

export interface RankMethodOption {
  key: MethodKey | string;
  label: string;
  unit: string;
}

export interface RankingViewOption {
  id: RankingViewId;
  label: string;
  available: boolean;
  methods: RankMethodOption[];
  athletesKey?: "athletes" | "perSeasonAthletes" | "peakAthletes";
  defaultKey?: string;
  blurb?: string;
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

/** Build Career / Per season / Peak 5 descriptors; UI shows only available views. */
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
      blurb:
        data.rankingViews?.career?.blurb ??
        "Sum of surplus above the threshold across a whole career.",
    },
    {
      id: "per_season",
      label: "Per season",
      available: Boolean(perSeason?.available && perSeason.methods?.length),
      methods: perSeason?.methods ?? [],
      athletesKey: "perSeasonAthletes",
      defaultKey: perSeason?.defaultKey,
      blurb:
        perSeason?.blurb ??
        "Career total divided by qualified seasons; at least five seasons required.",
    },
    {
      id: "peak_5",
      label: "Peak 5",
      available: Boolean(peak5?.available && peak5.methods?.length),
      methods: peak5?.methods ?? [],
      athletesKey: "peakAthletes",
      defaultKey: peak5?.defaultKey,
      blurb:
        peak5?.blurb ?? "Sum of an athlete’s five strongest single-season contributions.",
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
