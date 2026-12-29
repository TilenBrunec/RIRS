import { expect, test } from "@playwright/test";

import { panel, register, startAnalysis, uniqueEmail } from "./helpers";

test("analiza igralca, ki ni v tekmi, se ustavi z napako in jo uporabnik lahko izbriše s seznama", async ({
  page,
}) => {
  await register(page, uniqueEmail("ni-v-tekmi"));
  await startAnalysis(page, "Miha#EUNE");

  await expect(page.getByRole("main").getByRole("alert")).toContainText("ni v tekmi");
  await expect(page.getByRole("button", { name: "Poskusi znova" })).toBeVisible();
  await expect(panel(page, "Matchup kartica")).toHaveCount(0);

  await page.goto("/analize");
  const list = panel(page, "Analize aktivnih tekem");
  await expect(list.getByRole("link", { name: /Miha#EUNE/ })).toContainText("Ni v tekmi");

  page.once("dialog", (dialog) => void dialog.accept());
  await list.getByRole("button", { name: "Izbriši analizo Miha#EUNE" }).click();
  await expect(list.getByRole("link", { name: /Miha#EUNE/ })).toHaveCount(0);

  await page.reload();
  await expect(panel(page, "Analize aktivnih tekem").getByText("Še nimaš analiz.")).toBeVisible();
});
