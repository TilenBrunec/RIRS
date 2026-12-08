# 002 – Prilagoditev ravni razlage (US-13)

**Status:** implementirano
**Uporabniška zgodba:** US-13, F13
**Vloga:** Igralec (prijavljen); gost vedno vidi srednjo raven

## Problem

Priporočilo builda (US-04) vsem prikaže tri variante in razloge s številkami (deleži škode,
pick rate, win rate, vpliv na oceno modela). Nov igralec teh številk še ne razume in ga tri
variante zmedejo, izkušen igralec pa bi želel še več: kdaj je predmet situacijski in kdaj ga
zamenjati.

## Uporabniška zgodba

*Kot nov igralec želim enostavnejši prikaz analize, da me ne zasujejo številke, ki jih še ne
razumem.*

## Sprejemni kriteriji

- **AC-1:** Igralec na strani `/profil` v razdelku *Raven razlage* izbere *Začetnik*, *Srednji*
  ali *Napreden*; izbira se shrani v profil in velja tudi po ponovni prijavi. Nov uporabnik ima
  privzeto raven *Srednji*.
- **AC-2:** API zavrne neznano raven z 422; spremembo ravni lahko naredi samo prijavljen
  uporabnik (sicer 401).
- **AC-3:** Na ravni *Začetnik* priporočilo builda prikaže samo eno varianto (standardno), razlogi
  predmetov ne vsebujejo številk (brez %, deležev, vpliva na oceno), skrite so statistike run,
  začetnih predmetov in minute nakupa.
- **AC-4:** Na ravni *Srednji* je prikaz enak kot doslej (vse variante, razlogi s številkami).
- **AC-5:** Na ravni *Napreden* se prikažejo vse variante, številke in pri situacijskih predmetih
  pogoj, kdaj predmet kupiti ali zamenjati (npr. »Kupi, če ... sicer ...«).
- **AC-6:** Raven velja tudi ob preklopu stanja igre (*Gre mi dobro / Izenačeno / Gre mi slabo*).
- **AC-7:** Na strani analize je ob priporočilu prikazana oznaka trenutne ravni s povezavo na
  `/profil`, kjer jo igralec spremeni.

## Robni primeri

- Gost ali neprijavljen uporabnik: raven *Srednji*, brez oznake za spremembo.
- Stara analiza brez podatka o situacijskih predmetih: na ravni *Napreden* pogoj manjka, ostalo deluje.
- Priporočilo z modelom (ne pravili): pogojev ni, ker model ne loči situacijskih predmetov.

## Preverjanje v aplikaciji

Agent je UI preveril s Playwright MCP (prijava, `/profil`, analiza `Luka#EUNE`):

| Začetnik | Napreden | Izbira na profilu |
|---|---|---|
| ![Začetnik](slike/us13-zacetnik.png) | ![Napreden](slike/us13-napreden.png) | ![Profil](slike/us13-profil.png) |

## Izven obsega

- Prilagajanje matchup kartice, profila sloga in načrta igre glede na raven.
- Raven za goste, shranjena v brskalniku.
