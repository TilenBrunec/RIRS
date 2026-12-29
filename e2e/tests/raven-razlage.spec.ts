import { expect, test } from "@playwright/test";

import { panel, register, startAnalysis, uniqueEmail } from "./helpers";

test("uporabnik izbere raven razlage Začetnik in v analizi dobi eno varianto builda brez številk", async ({
  page,
}) => {
  await register(page, uniqueEmail("raven"));

  const levels = page.getByRole("radiogroup", { name: "Raven razlage" });
  await expect(levels.getByRole("radio", { name: /Srednji/ })).toHaveAttribute("aria-checked", "true");
  await levels.getByRole("radio", { name: /Začetnik/ }).click();
  await expect(panel(page, "Raven razlage").getByRole("status")).toContainText("shranjena");

  await page.reload();
  await expect(
    page.getByRole("radiogroup", { name: "Raven razlage" }).getByRole("radio", { name: /Začetnik/ }),
  ).toHaveAttribute("aria-checked", "true");

  await startAnalysis(page, "Luka#EUNE");
  const build = panel(page, /Priporočilo builda · /);
  await expect(build.getByText("Raven razlage: Začetnik")).toBeVisible();
  await expect(build.getByRole("tablist", { name: "Variante builda" }).getByRole("tab")).toHaveCount(1);
  await expect(build.getByText(/\d+\s?%/)).toHaveCount(0);

  await build.getByRole("link", { name: "Spremeni raven" }).click();
  await expect(page).toHaveURL(/\/profil$/);
});
