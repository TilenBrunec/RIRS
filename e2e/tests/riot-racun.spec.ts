import { expect, test } from "@playwright/test";

import { panel, register, uniqueEmail } from "./helpers";

test("uporabnik poveže Riot račun z verifikacijo ikone in ga po osvežitvi najde na profilu", async ({
  page,
}) => {
  await register(page, uniqueEmail("riot"));

  const accounts = panel(page, "Povezani Riot računi");
  await expect(accounts.getByText("Še nimaš povezanega Riot računa.")).toBeVisible();

  const link = panel(page, "Poveži Riot račun");
  await link.getByLabel("Riot ID").fill("Luka#EUNE");
  await link.getByLabel("Regija").selectOption("eun1");
  await link.getByRole("button", { name: "Začni verifikacijo" }).click();

  await expect(link.getByText("Luka#EUNE")).toBeVisible();
  await expect(link.getByRole("img", { name: /Profilna ikona \d+/ })).toBeVisible();
  await link.getByRole("button", { name: "Simuliraj zamenjavo ikone" }).click();
  await expect(link.getByRole("status")).toContainText("Ikona je nastavljena");
  await link.getByRole("button", { name: "Preveri" }).click();

  await expect(accounts.getByRole("status")).toContainText("Račun Luka#EUNE je verificiran.");

  await page.reload();
  const item = panel(page, "Povezani Riot računi").getByRole("listitem");
  await expect(item).toHaveCount(1);
  await expect(item).toContainText("Luka#EUNE");
  await expect(item).toContainText("verificiran");
});
