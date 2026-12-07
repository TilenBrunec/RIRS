---
name: pisanje-adr
description: Uporabi, ko je treba zapisati arhitekturno odločitev (nova knjižnica, shranjevanje podatkov, način izračuna, integracija) ali ko uporabnik reče "napiši ADR". Ustvari docs/adr/NNNN-<ime>.md po projektni predlogi (MADR, slovensko).
---

# Pisanje ADR

1. Številka: največja v `docs/adr/` + 1, štirimestno (`0009`). Ime datoteke:
   `NNNN-kratek-opis-s-pomisljaji.md`.
2. Kopiraj strukturo iz `docs/adr/adr-template.md` (frontmatter `status`, `date`,
   `decision-makers`). Status nove odločitve je `accepted`, če jo uporabnik potrdi, sicer `proposed`.
3. Vsebina:
   - **Kontekst in problem** – 2–3 stavki, lahko kot vprašanje.
   - **Dejavniki odločitve** – omejitve iz projekta (Riot API pravila, brezplačno gostovanje
     Render/Vercel, ADR-0004 delavci, US sprejemni kriteriji).
   - **Obravnavane možnosti** – vsaj dve realni.
   - **Odločitev** in **Posledice** (dobro/slabo).
   - **Potrditev** – kateri test ali pregled dokazuje izvedbo.
4. Sklici: v ustrezni spec/plan dodaj povezavo na ADR; če ADR nadomesti starejšega, staremu
   spremeni status v `superseded by ADR-NNNN`.
5. Slog: slovenščina, kratki stavki, brez marketinških pridevnikov. Datum v obliki `YYYY-MM-DD`.
