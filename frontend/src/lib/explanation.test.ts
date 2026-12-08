import { describe, expect, it } from "vitest";

import {
  DEFAULT_LEVEL,
  EXPLANATION_LEVELS,
  levelLabel,
  levelOf,
  needsAdaptedRecommendation,
} from "./explanation";

describe("raven razlage (US-13)", () => {
  it("ponudi tri ravni v vrstnem redu začetnik, srednji, napreden", () => {
    expect(EXPLANATION_LEVELS.map((level) => level.label)).toEqual(["Začetnik", "Srednji", "Napreden"]);
  });

  it("privzeta raven je srednja, tudi za gosta", () => {
    expect(DEFAULT_LEVEL).toBe("intermediate");
    expect(levelOf(null)).toBe("intermediate");
    expect(levelOf({})).toBe("intermediate");
  });

  it("uporabi raven iz profila prijavljenega uporabnika", () => {
    expect(levelOf({ explanation_level: "beginner" })).toBe("beginner");
  });

  it("prilagojeno priporočilo potrebujeta samo začetnik in napreden", () => {
    expect(needsAdaptedRecommendation("beginner")).toBe(true);
    expect(needsAdaptedRecommendation("intermediate")).toBe(false);
    expect(needsAdaptedRecommendation("advanced")).toBe(true);
  });

  it("vrne slovensko oznako ravni", () => {
    expect(levelLabel("advanced")).toBe("Napreden");
  });
});
