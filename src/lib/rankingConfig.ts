import type { MethodKey, RankingAthlete, RankingsFile } from "./types";

/**
 * Ranking schema adapter.
 * v4 will ship field-dominance totals (sum of max(0, z−2) over all seasons).
 * Until then we map the essay's "headline" slot onto the v3 normalized integral
 * and keep the gap-over-#2 integral for "The most untouchable".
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
  // Interim: v3 per-sport normalized integral stands in for field dominance.
  return [
    {
      key: "total_norm",
      label: "Per-sport normalized (interim headline)",
      unit: "typical #1 years · pending field-dominance swap",
    },
    {
      key: "total",
      label: "Raw gap integral (interim)",
      unit: "SD · seasons at #1",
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
