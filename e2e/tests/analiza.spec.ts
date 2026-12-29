import { expect, test } from "@playwright/test";

import { panel, register, startAnalysis, uniqueEmail } from "./helpers";

test("prijavljen uporabnik analizira aktivno tekmo in jo po osvežitvi najde med svojimi analizami", async ({
  page,
}) => {
  await register(page, uniqueEmail("analiza"));
  await startAnalysis(page, "Luka#EUNE");
  const analysisUrl = page.url();

  await expect(page.getByRole("heading", { level: 1 })).toContainText("Luka#EUNE");
  await expect(panel(page, "Nasprotna ekipa").getByRole("listitem")).toHaveCount(5);
  await expect(panel(page, "Profil nasprotne sestave")).toBeVisible();
  await expect(panel(page, "Matchup kartica")).toBeVisible();
  await expect(panel(page, /Priporočilo builda · /)).toBeVisible();
  await expect(panel(page, "Načrt igre")).toBeVisible();

  await page.getByRole("banner").getByRole("link", { name: /analize/i }).click();
  await expect(page).toHaveURL(/\/analize$/);
  await page.reload();

  const item = panel(page, "Analize aktivnih tekem").getByRole("link", { name: /Luka#EUNE/ });
  await expect(item).toHaveCount(1);
  await expect(item).toContainText("Neuspešna");
  await item.click();
  await expect(page).toHaveURL(analysisUrl);
  await expect(panel(page, "Matchup kartica")).toBeVisible();
});
