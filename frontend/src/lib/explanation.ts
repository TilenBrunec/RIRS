export type ExplanationLevel = "beginner" | "intermediate" | "advanced";

export const DEFAULT_LEVEL: ExplanationLevel = "intermediate";

export const EXPLANATION_LEVELS: { key: ExplanationLevel; label: string; description: string }[] = [
  {
    key: "beginner",
    label: "Začetnik",
    description: "Ena varianta builda in preprosti razlogi brez številk.",
  },
  {
    key: "intermediate",
    label: "Srednji",
    description: "Vse variante builda z razlogi in osnovnimi številkami.",
  },
  {
    key: "advanced",
    label: "Napreden",
    description: "Vse variante, vse številke in pogoji za situacijske predmete.",
  },
];

export function levelOf(user: { explanation_level?: ExplanationLevel } | null): ExplanationLevel {
  return user?.explanation_level ?? DEFAULT_LEVEL;
}

export function levelLabel(level: ExplanationLevel): string {
  return EXPLANATION_LEVELS.find((option) => option.key === level)?.label ?? level;
}

export function needsAdaptedRecommendation(level: ExplanationLevel): boolean {
  return level !== DEFAULT_LEVEL;
}
