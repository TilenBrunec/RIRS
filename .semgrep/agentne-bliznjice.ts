import { describe, expect, it, test } from "vitest";

export async function nalozi(url: string) {
  // ruleid: ts-prazen-catch
  try {
    return await fetch(url);
  } catch {}
}

export async function naloziZNapako(url: string) {
  // ruleid: ts-prazen-catch
  try {
    return await fetch(url);
  } catch (e) {}
}

export function obljuba(url: string) {
  // ruleid: ts-prazen-catch
  return fetch(url).catch(() => {});
}

export async function naloziPravilno(url: string) {
  // ok: ts-prazen-catch
  try {
    return await fetch(url);
  } catch (e) {
    throw new Error(String(e));
  }
}

// ruleid: ts-izoliran-ali-preskocen-test
test.only("samo ta test", () => expect(1).toBe(1));

// ruleid: ts-izoliran-ali-preskocen-test
it.skip("preskočen", () => expect(1).toBe(1));

// ruleid: ts-izoliran-ali-preskocen-test
describe.only("skupina", () => {});

// ok: ts-izoliran-ali-preskocen-test
test("navaden test", () => expect(1).toBe(1));
