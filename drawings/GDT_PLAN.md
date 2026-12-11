# Drawing & GD&T plan

Standard: ISO GPS (ISO 1101 geometrical tolerancing, ISO 5459 datums), dimensions in mm.
General tolerances: ISO 2768-mK for anything not toleranced.
Sheet: A3 landscape, first-angle projection.

Legend for the *Source* column:
- **SAAMI**: value and tolerance taken from the SAAMI 308 WIN drawing.
- **DESIGN**: geometric tolerance chosen by us (SAAMI defines size limits only, no form/orientation/location tolerances). Values are engineering judgement and are stated as such in the README.

---

## 1. Case — `case_762x51.prt`

### Datums
| Datum | Feature | Why |
|---|---|---|
| **A** | Axis of the body cone (between body start and shoulder) | The body locates the cartridge radially in the chamber. |
| **B** | Datum target circle Ø10.16 (basic) on the shoulder cone | The cartridge headspaces on the shoulder: this is where it touches the chamber. Same datum as in the stack-up. |

### Views
- Front view, scale 5:1 (no section: the model is a solid outer envelope; a section adds no information until the case interior is modelled in project 2).
- Detail **X** (5:1): extractor groove and rim.
- Detail **Y** (5:1): shoulder with datum B target.

### Dimensions
| Feature | Dimension | Source |
|---|---|---|
| Headspace (head face to datum B) | 41.50 −0.18 | SAAMI |
| Case length | 51.18 −0.51 | SAAMI |
| Body Ø at 5.08 (basic) | Ø11.946 −0.20 | SAAMI |
| Body Ø at shoulder | Ø11.531 −0.20 | SAAMI |
| Shoulder half angle | 20° (basic) | SAAMI |
| Neck Ø | Ø8.725 −0.20 | SAAMI (general body note applied) |
| Rim Ø | Ø12.01 −0.25 | SAAMI |
| Rim thickness | 1.37 −0.25 | SAAMI |
| Groove Ø / width | Ø10.39 −0.51 / 1.40 +0.25 | SAAMI |
| Rim bevel / groove ramp | 35° / 36° (basic) | SAAMI (angle reference: axis) |

### Geometric tolerances
| Feature | Frame | Source / reason |
|---|---|---|
| Neck | ↗ circular run-out **0.08** \| A | DESIGN: neck-to-body run-out drives bullet alignment with the bore. |
| Shoulder cone | ⌓ profile of a surface **0.10** \| A \| B | DESIGN: controls the cone that carries datum B. |
| Head face | ⟂ perpendicularity **0.05** \| A | DESIGN: a tilted head gives uneven bolt-face contact. |

---

## 2. Chamber — `chamber_762x51.prt`

### Datums
| Datum | Feature | Why |
|---|---|---|
| **A** | Axis of the chamber body cone | Mirrors case datum A. |
| **B** | Datum target circle Ø10.16 (basic) on the chamber shoulder | Mirrors case datum B (headspace). |
| **C** | Breech face | The bolt face: headspace is measured from here. |

### Views
- Front view, full section along the axis, scale 2:1.
- Detail **Z** (5:1): neck, throat and leade.

### Dimensions
| Feature | Dimension | Source |
|---|---|---|
| Headspace (breech face C to datum B) | 41.40 +0.26 | SAAMI |
| Chamber length (to end of neck) | 51.44 +0.38 | SAAMI |
| Body Ø at 5.08 (basic) | Ø11.974 +0.05 | SAAMI |
| Shoulder Ø | Ø11.561 +0.05 | SAAMI |
| Neck Ø (rear / front) | Ø8.793 / Ø8.740 +0.05 | SAAMI |
| Throat Ø | Ø7.87 +0.05 | SAAMI |
| Leade half angle | 1°45' (basic) | SAAMI |
| Bore (land) Ø | Ø7.62 | SAAMI (rifling not modelled) |

### Geometric tolerances
| Feature | Frame | Source / reason |
|---|---|---|
| Throat and bore | ↗ circular run-out **0.02** \| A | DESIGN: chamber-to-bore alignment; the reamer and bore must share an axis. |
| Breech face C | ⟂ perpendicularity **0.02** \| A | DESIGN: mirrors the case head control. |

---

## 3. Assembly — `assembly_762x51.prt`

Purpose: show the stack-up result, not to manufacture.

- Section view along the axis, scale 2:1, worst case (MAX cartridge in MIN chamber).
- Detail **H** (20:1): case head vs. breech face — case head stands **0.10 mm** proud → bolt cannot close (stack-up chain 1, WC min −0.100).
- Detail **N** (50:1): neck diametral clearance **0.015 mm** (chain 3, smallest margin).
- Note block with the stack-up summary table (WC / RSS / Monte Carlo ppm) and a reference to `results/`.
