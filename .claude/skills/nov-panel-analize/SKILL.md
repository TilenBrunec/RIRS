---
name: nov-panel-analize
description: Uporabi, ko dodajaš nov prikaz (panel) na stran analize /analiza/[id] ali spreminjaš obstoječega v frontend/src/components/analysis/. Opisuje tipe v lib/analysis.ts, vizualni slog (Panel, barve teme), dostopnost in Vitest teste.
---

# Nov panel na strani analize

## Postopek

1. **Tip** v `frontend/src/lib/analysis.ts` – zrcali JSON iz backenda (snake_case polja),
   unije nizov za stanja (`"lane" | "mid" | "late"`). Klic API kot `fetchX(analysisId)` z
   `apiGet<T>` in `encodeURIComponent`.
2. **Čiste pomožne funkcije** (oznake, razvrščanje, besedila) izvozi iz `lib/` – te testiraš z
   Vitest; komponente same niso testirane (okolje `node`, brez DOM).
3. **Komponenta** `frontend/src/components/analysis/<ime>-panel.tsx`:
   - `"use client";` na vrhu, izvoz `export function ImePanel(...)`.
   - ovoj `<Panel title="..." accent="primary|secondary|error">` iz `@/components/ui/panel`;
   - podnaslovi: `font-label text-xs tracking-widest text-on-surface-variant uppercase`;
   - kartice: `rounded-sm border border-outline/40 bg-surface-container-low px-3 py-2`;
   - prednost = `secondary`, nevarnost/zaostanek = `error`, poudarek = `primary`;
   - nalaganje: besedilo `Nalagam ...`, napaka: `<FormMessage tone="error">`;
   - seznami s semantičnimi `<ol>/<ul>`, `aria-label` na skupinah, brez barve kot edine
     informacije (dodaj besedilo ali oznako).
   - Barve in pisave samo iz teme (`globals.css`), brez hex vrednosti; vzor je `design/*.html`.
4. **Vstavi panel** v `components/analysis/analysis-view.tsx` pod pogojem
   `analysis.status === "completed"`, na mesto, ki ga določa plan.
5. **Test** v `frontend/src/lib/analysis.test.ts` (ali `lib/<ime>.test.ts`): pomožne funkcije in
   URL klica (`stubFetch`).
6. **Preveri:** `npm run lint && npx tsc --noEmit && npm run test`.
7. **Preveri v brskalniku** s Playwright MCP: `docker compose up -d --build`, prijava,
   analiza `Luka#EUNE` (EUNE), posnetek panela v `.playwright-mcp/` in kopija v
   `docs/specs/NNN-*/slike/`. Komponente niso pokrite z Vitest, zato je to edini preizkus UI.

## Pogoste napake

- `useEffect` brez preklica: ob zamenjavi analize uporabi zastavico `cancelled`.
- Nov tip ni dodan v `Analysis`, kadar podatek pride po SSE – če se nalaga z ločenim klicem,
  ga v `Analysis` ne dodajaj.
- Uporaba `localhost` v klicih – vedno `apiGet` (naslov iz `NEXT_PUBLIC_API_URL`).
