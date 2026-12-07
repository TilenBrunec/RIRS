---
name: nova-api-koncna-tocka
description: Uporabi, ko dodajaš ali spreminjaš končno točko FastAPI v backend/app/api/routes/ (npr. nov GET pod /analyses/{id}/...). Opisuje ločitev logike od route, napake v slovenščini in obvezne teste (enotske in API na bazi).
---

# Nova končna točka API

## Postopek

1. **Logika kot čista funkcija** v `backend/app/<domena>/<modul>.py`.
   - Vhod so modeli/dicti, izhod `dict` (JSON-serializable) ali dataclass.
   - Brez `Session`, brez Riot API. Konstante (pragovi) na vrhu modula, VELIKE_ČRKE.
2. **Branje iz baze** v `app/analysis/pipeline.py` (ali modulu domene): funkcija, ki prejme
   `Session` in `LiveAnalysis`, prebere šampione (`select(Champion).where(Champion.id.in_(ids))`)
   in pokliče čisto funkcijo.
3. **Route** v `app/api/routes/<router>.py`:
   - odvisnosti iz `app.api.deps` (`DbSession`, `CurrentUser`, `OptionalUser`),
     za obstoječo analizo `ExistingAnalysisId`;
   - nedokončana analiza → `409` z `"Analiza še ni končana ali nima tekme."`;
   - neveljaven vnos → `422`, ni podatkov → `404`; sporočila so slovenski stavki s piko;
   - parametri poizvedbe z `Annotated[..., Query(description=...)]`.
   - Riot API sme klicati samo delavec (ADR-0004) – route ga ne kliče.
4. **Testi** (oboji obvezni):
   - `backend/tests/test_<modul>.py` – čista funkcija; šampione ustvari s pomočnikom po vzoru
     `champ()` iz `tests/test_matchup.py` (brez baze, teče vedno).
   - `backend/tests/db/test_analyses_api.py` (ali nova `test_<x>_api.py`) – uporabi fiksturi
     `api`, `db` in pomočnika `start(api)`; preveri 200, 404, 409. `Luka#EUNE` je v tekmi,
     `Miha#EUNE` ni. Testi baze tečejo samo s `TEST_DATABASE_URL` (CI jih vedno požene).
   - Imena testov so slovenski stavki.
5. **Frontend tip in klic** v `frontend/src/lib/analysis.ts` (`apiGet<T>(...)`, ID skozi
   `encodeURIComponent`) in test URL-ja v `src/lib/analysis.test.ts` (glej `stubFetch`).
6. **Preveri:** `uv run ruff check . && uv run ruff format --check . && uv run pytest`.
7. README: če je točka namenjena uporabniku API, jo omeni v razdelku *Backend brez Dockerja*.

## Primer route

```python
@router.get("/{analysis_id}/plan")
def get_game_plan(analysis_id: ExistingAnalysisId, db: DbSession) -> dict[str, Any]:
    analysis = db.get_one(LiveAnalysis, analysis_id)
    if analysis.status != AnalysisStatus.COMPLETED or not analysis.participants:
        raise HTTPException(status.HTTP_409_CONFLICT, "Analiza še ni končana ali nima tekme.")
    return build_game_plan_for(db, analysis)
```

## Pogoste napake

- Pozabljen `encodeURIComponent` v klicu frontenda.
- Migracija, kjer zadostuje izračun ob zahtevi – stolpec dodaj samo, če je rezultat drag ali
  se mora ohraniti (US-15: odprta analiza mora biti enaka kot ob nastanku).
