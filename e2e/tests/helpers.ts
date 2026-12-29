import { expect, type Page } from "@playwright/test";

export const PASSWORD = "e2e-geslo-12345";

export function uniqueEmail(prefix: string): string {
  const suffix = `${Date.now()}-${Math.floor(Math.random() * 1e6)}`;
  return `${prefix}-${suffix}@example.com`;
}

export async function register(page: Page, email: string, password = PASSWORD): Promise<void> {
  await page.goto("/registracija");
  await page.getByLabel("E-pošta").fill(email);
  await page.getByLabel("Geslo").fill(password);
  await page.getByRole("button", { name: "Ustvari račun" }).click();
  await expect(page).toHaveURL(/\/profil$/);
  await expect(page.getByRole("heading", { level: 1, name: email })).toBeVisible();
}

export async function login(page: Page, email: string, password = PASSWORD): Promise<void> {
  await page.goto("/prijava");
  await page.getByLabel("E-pošta").fill(email);
  await page.getByLabel("Geslo").fill(password);
  await page.getByRole("main").getByRole("button", { name: "Prijava" }).click();
  await expect(page).toHaveURL(/\/profil$/);
}

export async function startAnalysis(page: Page, riotId: string): Promise<void> {
  await page.goto("/");
  await page.getByLabel("Riot ID igralca").fill(riotId);
  await page.getByLabel("Regija").selectOption("eun1");
  await page.getByRole("button", { name: "Analiziraj tekmo" }).click();
  await expect(page).toHaveURL(/\/analiza\/[0-9a-f-]{36}$/);
}

export function panel(page: Page, title: string | RegExp) {
  return page.locator("section").filter({ has: page.getByRole("heading", { level: 2, name: title }) });
}
