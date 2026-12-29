import { expect, test } from "@playwright/test";

import { login, register, uniqueEmail } from "./helpers";

test("uporabnik se registrira, odjavi in znova prijavi ter ostane prijavljen po osvežitvi", async ({
  page,
}) => {
  const email = uniqueEmail("prijava");
  await register(page, email);

  const header = page.getByRole("banner");
  await expect(header.getByRole("link", { name: email })).toBeVisible();
  await header.getByRole("button", { name: "Odjava" }).click();
  await expect(page).toHaveURL(/\/$/);
  await expect(header.getByRole("link", { name: "Prijava" })).toBeVisible();

  await page.goto("/prijava");
  await page.getByLabel("E-pošta").fill(email);
  await page.getByLabel("Geslo").fill("napacno-geslo");
  await page.getByRole("main").getByRole("button", { name: "Prijava" }).click();
  await expect(page.getByRole("main").getByRole("alert")).toBeVisible();
  await expect(page).toHaveURL(/\/prijava$/);

  await login(page, email);
  await page.reload();
  await expect(page.getByRole("heading", { level: 1, name: email })).toBeVisible();
  await expect(header.getByRole("link", { name: email })).toBeVisible();
});
