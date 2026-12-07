# 001 – Načrt igre po fazah (US-08)

**Status:** implementirano
**Uporabniška zgodba:** US-08, F08
**Vloga:** Igralec (deluje tudi za gosta, ker analiza aktivne tekme ne zahteva prijave)

## Problem

Analiza danes pove, kaj kupiti (US-04), kdaj je igralec močnejši od linijskega nasprotnika (US-05)
in kaj je nevarno v nasprotni ekipi (US-03). Ne pove pa, kaj naj igralec dela, ko zapusti linijo:
kako upravljati val minionov, kdaj se boriti za objektive in kako se postaviti v poznih bojih.
Igralec mora podatke iz treh panelov sam povezati v načrt.

## Uporabniška zgodba

*Kot igralec želim kratek načrt za linijsko fazo, sredino in konec igre, da vem, kaj delati tudi
po tem, ko zapustim linijo.*

## Sprejemni kriteriji

- **AC-1:** Načrt ima natanko tri dele v vrstnem redu: *Linijska faza*, *Sredina igre*,
  *Pozna igra*; vsak del ima 2–3 točke.
- **AC-2:** Linijska faza vsebuje točko o upravljanju vala minionov (zamrzni / počasi gradi /
  hitro potisni) z razlogom, ki se sklicuje na matchup (okno prednosti ali zaostanka proti
  linijskemu nasprotniku) ali na izenačeno stanje.
- **AC-3:** Sredina igre poveže vsaj en objektiv (zmaj, Herald, Baron) z oknom moči
  uporabnikove ekipe (zgodnja igra, izenačeno, pozna igra), okno moči ekipe je prikazano z razlogom.
- **AC-4:** Pozna igra vsebuje nasvet za pozicioniranje glede na najmočnejšo grožnjo nasprotne
  sestave (US-03) in našteje šampione, ki jo povzročajo.
- **AC-5:** Če ima nasprotni jungler (šampion s Smite) visok engage ali CC (ocena ≥ 2),
  linijska faza vsebuje opozorilo o gankih z imenom junglerja.
- **AC-6:** Načrt je na voljo samo za končano analizo z udeleženci; sicer API vrne 409 s
  sporočilom "Analiza še ni končana ali nima tekme.", neobstoječa analiza vrne 404.
- **AC-7:** Na strani analize je panel *Načrt igre* prikazan pod matchup kartico, ko je analiza
  končana; med nalaganjem prikaže "Nalagam načrt ...", ob napaki sporočilo o napaki.

## Robni primeri

- Linijski nasprotnik ni določen (matchup brez nasprotnika): upravljanje vala se opre na
  izenačeno stanje in to pove v razlogu.
- Šampionov ni v bazi znanja (brez uvoza Data Dragon): načrt še vedno vrne tri dele z 2 točkama
  (splošni nasveti), okno moči ekipe je "izenačeno".
- Nasprotna sestava nima groženj: pozna igra uporabi splošen nasvet o pozicioniranju.

## Izven obsega

- Prilagajanje načrta stanju igre (ahead/behind) in ravni razlage (US-13).
- Časovniki objektivov v realnem času (izven obsega projekta, glej 02-funkcionalnosti).
- Shranjevanje načrta v bazo (glej ADR-0009).
