---
name: specifikacijski-tok
description: Uporabi, ko uporabnik želi razviti novo uporabniško zgodbo (US-xx) ali večjo funkcionalnost. Vodi skozi spec.md → plan.md → tasks.md v docs/specs/NNN-ime/ in implementacijo po nalogah s testi.
---

# Specifikacijski tok

Funkcionalnost razvijaš v petih korakih. Po koraku 1 in 2 se ustavi in počakaj, da uporabnik
dokument pregleda (razen če je izrecno rekel, da nadaljuješ brez ustavljanja).

## 0. Priprava

1. Preberi zgodbo v `docs/05-uporabniske-zgodbe.md` in opis funkcionalnosti v
   `docs/02-funkcionalnosti-in-obseg.md`.
2. Preveri `docs/07-pregled-projekta.md`, kaj že obstaja, in poišči sorodno kodo
   (`app/<domena>/`, `src/components/analysis/`).
3. Naslednja številka: `ls docs/specs` → `NNN` = največja + 1 (trimestno, `001`).
   Mapa: `docs/specs/NNN-<kratko-ime-s-pomisljaji>/`.

## 1. spec.md (KAJ in ZAKAJ, brez tehnologije)

Uporabi `templates/spec.md`. Sprejemni kriteriji morajo biti preverljivi (število, besedilo,
pogoj). Vsak kriterij dobi oznako `AC-1`, `AC-2` … – nanje se sklicujejo naloge in testi.

## 2. plan.md (KAKO)

Uporabi `templates/plan.md`. Navedi: vire podatkov (kateri stolpci/JSONB polja), nove module in
datoteke, API (pot, odgovor, napake), UI (kateri panel, kje na strani), odločitve z utemeljitvijo
(ob večji odločitvi še ADR s skillom `pisanje-adr`), tveganja in kaj je izven obsega.
Ne dodajaj migracij ali novih odvisnosti, če niso nujne – to vpiši kot odločitev.

## 3. tasks.md

Uporabi `templates/tasks.md`. Naloge so majhne (≤ ~1 ura), po vrstnem redu odvisnosti, vsaka s
potrditvijo (kateri test/ukaz dokazuje, da je narejena) in povezavo na `AC-x`.
Testi so naloga pred ali skupaj z implementacijo, ne na koncu.

## 4. Implementacija

- Za vsako nalogo: koda → test → lint → `[x]` v tasks.md.
- Backend končna točka: skill `nova-api-koncna-tocka`. Frontend panel: skill `nov-panel-analize`.
- Na koncu poženi celoten nabor iz razdelka *Pravilo pred oddajo* v `AGENTS.md`.

## 5. Pull request

- Veja `feat/usNN-<ime>`, commiti po konvenciji (`feat: …`, `test: …`, `docs: …`).
- V opis PR: povezava na spec, seznam AC s statusom, uporabljeno orodje in model, kolikokrat je
  bil potreben ročni poseg in kaj je bilo zaradi tega dodano v `AGENTS.md` ali skille.
- V `docs/07-pregled-projekta.md` posodobi stanje funkcionalnosti.
