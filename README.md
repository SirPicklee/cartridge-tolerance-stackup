# Cartridge Tolerance Stack-up Analysis — 7.62×51 mm

Dimensional fit analysis between a 7.62×51 mm (.308 Win) cartridge and its chamber: worst-case, RSS and Monte Carlo tolerance stack-up, a process-capability sensitivity study, parametric CAD in Siemens NX and ISO GD&T drawings.

> **Public sources only.** All dimensions come from publicly available standards (ANSI/SAAMI Z299.4-2025, C.I.P. TDCC). See [`data/SOURCES.md`](data/SOURCES.md). NATO military chamber drawings are not public and are not used.

---

## Key results

| Chain | Worst case [mm] | RSS (±3σ) [mm] | Monte Carlo interference |
|---|---|---|---|
| 1 Headspace (chamber HS − cartridge HS) | **−0.100 … +0.340** | −0.038 … +0.278 | **~9 950 ppm** (normal), ~107 000 ppm (uniform) |
| 2 Case mouth to end of chamber neck | +0.180 … +1.250 | +0.385 … +1.045 | 0 |
| 3 Diametral clearances (body, shoulder, neck, rim, bullet/throat) | ≥ +0.015 | ≥ +0.037 | 0 |

1. **The SAAMI drawing itself allows headspace interference.** The maximum cartridge headspace (1.634″ / 41.50 mm) is 0.10 mm longer than the minimum chamber headspace (1.630″ / 41.40 mm). In the worst case the case head stands 0.10 mm proud of the breech face and the bolt cannot close (see the assembly drawing, detail B).
2. **With both parts centred and Cp = 1, about 1 % of cartridge–chamber pairs interfere.** Hand check: mean clearance 0.12 mm, σ = 0.052 mm → z = 2.3 → ≈ 1 %, matching the Monte Carlo result.
3. **Process capability is the lever, not the target mean.** The cartridge maker controls only the cartridge. Shifting the cartridge headspace mean down reduces interference but raises scrap:

| Cartridge Cp | Mean shift for ≤ 100 ppm interference | Scrap at that shift |
|---|---|---|
| 1.00 | −0.070 mm | 25 % |
| 1.33 | −0.050 mm | 3.8 % |
| 1.67 | −0.040 mm | 0.27 % |
| 2.00 | −0.030 mm | **32 ppm** |

**Recommendation:** run the cartridge headspace process at **Cp ≈ 2** with the mean set **0.03 mm below band centre** — this is exactly **Cpk = 1.33**, the common industrial minimum. Raising Cp alone (no shift) only cuts interference ~3×, because the chamber's own spread remains.

![Headspace Monte Carlo](results/mc_1_headspace.png)
![Sensitivity: mean shift × Cp](results/sensitivity_headspace.png)

---

## Method

- **Data:** `data/dimensions_762x51.csv` — SAAMI 308 WIN cartridge (maximum) and chamber (minimum) dimensions with tolerances.
- **Chains** (`analysis/stackup.py`): clearance = Σ(sign × dimension). The cartridge headspaces on the shoulder, so chain 2 is referenced to the shoulder datum. Chamber L3 and HS are cut by the same reamer and are **correlated**, so they enter as one dimension D = L3 − HS. Modelling them as independent overstated the variation by 0.26 mm (first iteration in `archive/`).
- **Worst case / RSS:** RSS assumes centred normal distributions with tolerance = ±3σ.
- **Monte Carlo** (`analysis/montecarlo.py`): 10⁶ samples, fixed seed; truncated normal (out-of-tolerance parts rejected) and uniform scenarios.
- **Sensitivity** (`analysis/sensitivity.py`): cartridge HS mean shift 0 … −0.10 mm × Cp 1.0 / 1.33 / 1.67 / 2.0, 2·10⁶ samples per point, Poisson error bars; scrap computed analytically.

## Validation

- Chains with positive worst-case clearance show exactly 0 interference in Monte Carlo.
- Monte Carlo σ matches RSS/3 (e.g. chain 2: 0.109 vs 0.110 mm); headspace interference matches the normal-table hand check (~1 %).
- Cp = 1, zero shift reproduces the Monte Carlo result exactly (same seed); scrap at zero shift = 2 700 ppm (±3σ) and 50 % when the mean sits on the lower limit, as expected.
- Uniform-scenario histogram is a trapezoid, as the sum of two unequal uniforms should be.
- CAD geometry, computed from angles and diameters, reproduces the SAAMI drawing: neck start 43.475 (SAAMI 43.475), headspace datum at 41.503 (41.50), chamber throat at 52.045 (52.039), case body start 3.851 (C.I.P. E = 3.85).
- Results below ~10 ppm carry ±30 % or more statistical uncertainty (shown as error bars).

## CAD and drawings

| File | Content |
|---|---|
| `cad/case_762x51.prt` | Case outer envelope (maximum cartridge), built from NX expressions by `build_case.py` |
| `cad/chamber_762x51.prt` | Minimum chamber in a barrel stub, `build_chamber.py` |
| `cad/assembly_762x51.prt` | Cartridge seated on the shoulder datum — worst case, `build_assembly.py` |
| `drawings/case_762x51.pdf` | ISO GD&T drawing, datums A (body axis) and B (headspace datum Ø10.16) |
| `drawings/chamber_762x51.pdf` | Section drawing, datums A, B, C (breech face) |
| `drawings/assembly_762x51.pdf` | Worst-case assembly, detail B 10:1 showing the 0.10 mm interference |
| `drawings/GDT_PLAN.md` | Datum and tolerance rationale |

Size tolerances come from SAAMI. **Geometric tolerances (run-out, profile, perpendicularity) are design choices** — SAAMI defines size limits only — and are justified in `GDT_PLAN.md`. Drawings follow ISO GPS (ISO 1101), first-angle projection.

## Limitations

- Commercial .308 Win / SAAMI dimensions; NATO 7.62 chambers have a longer headspace and are not modelled.
- Case modelled as an outer envelope (interior follows in the deep-drawing FEA project); rifling not modelled.
- Neck diameter tolerance is an interpretation of the drawing's general "body dia. −.008" note.
- Shoulder crush-fit (elastic deformation of the brass shoulder at bolt closure) is not modelled; it is a likely reason the 1 % predicted interference is not seen in service.
- **Out of scope:** cartridge overall length vs. magazine/feed geometry — requires weapon-specific data that is not public.

## How to run

```bash
pip install numpy matplotlib
python analysis/stackup.py
python analysis/montecarlo.py
python analysis/sensitivity.py
```
NX journals: open the part, `Tools > Journal > Play`, choose the script in `cad/`.

## Repository structure

| Folder | Content |
|---|---|
| `data/` | Dimensions and tolerances (CSV), sources |
| `analysis/` | Python: stack-up, Monte Carlo, sensitivity |
| `results/` | Tables and plots |
| `cad/` | NX parts and journals |
| `drawings/` | PDF drawings, GD&T plan |
| `archive/` | Earlier iterations, kept for traceability |
