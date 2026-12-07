import type { MethodKey, RankingAthlete, RankingsFile } from "./types";

/**
 * Ranking schema adapter for essay slots.
 * Headline = field dominance (v4). Untouchable = gap-over-#2 integral.
 */
export type EssayRankKind = "headline" | "untouchable";

export interface RankMethodOption {
  key: MethodKey | string;
  label: string;
  unit: string;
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

export function athletesFor(data: RankingsFile, kind: EssayRankKind): RankingAthlete[] {
  if (kind === "untouchable" && data.untouchableAthletes?.length) {
    return data.untouchableAthletes;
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
