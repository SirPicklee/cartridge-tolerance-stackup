# NX journal: 7.62x51 case outer envelope (max cartridge / MMC).
# Source: SAAMI Z299.4, 308 WIN cartridge drawing (rev. 06/03/2022).
# Run in NX: Tools > Journal > Play, with case_762x51.prt open.
# Re-running replaces the previous envelope (old revolve + its curves are deleted).
import math
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities

# name, value, unit, note  (created in the part if missing)
PARAMS = [
    ("case_L3", 51.18, "MilliMeter", "case length 2.015"),
    ("case_HS", 41.50, "MilliMeter", "headspace 1.634 to datum"),
    ("case_datum_D", 10.16, "MilliMeter", "headspace datum dia .400"),
    ("case_x_body_ref", 5.08, "MilliMeter", ".200 B"),
    ("case_P1", 11.946, "MilliMeter", ".4703 at .200"),
    ("case_x_shoulder", 39.62, "MilliMeter", "1.5598"),
    ("case_P2", 11.531, "MilliMeter", ".4540"),
    ("case_H", 8.725, "MilliMeter", ".3435 CYL"),
    ("case_shoulder_half_angle", 20.0, "Degrees", "20 B"),
    ("case_R1", 12.01, "MilliMeter", "rim .473"),
    ("case_E_rim", 1.37, "MilliMeter", "rim thickness .054"),
    ("case_rim_cyl", 0.99, "MilliMeter", "rim cylindrical length .039"),
    ("case_rim_bevel_angle", 35.0, "Degrees", "rim bevel 35 (from axis - interpretation)"),
    ("case_groove_D", 10.39, "MilliMeter", "extractor groove .409"),
    ("case_groove_width", 1.40, "MilliMeter", "groove flat .055"),
    ("case_groove_ramp_angle", 36.0, "Degrees", "groove-to-body ramp 36 (from axis)"),
]


def main():
    s = NXOpen.Session.GetSession()
    wp = s.Parts.Work
    lw = s.ListingWindow
    lw.Open()

    def param(name, value, unit):
        try:
            return wp.Expressions.FindObject(name).Value
        except Exception:
            try:
                wp.Expressions.CreateWithUnits("%s=%r" % (name, value),
                                               wp.UnitCollection.FindObject(unit))
            except Exception:
                pass
            return value

    p = {n: param(n, v, u) for n, v, u, _ in PARAMS}
    t = lambda deg: math.tan(math.radians(deg))

    # --- derived geometry -------------------------------------------------
    slope = (p["case_P2"] - p["case_P1"]) / 2 / (p["case_x_shoulder"] - p["case_x_body_ref"])
    r_body = lambda x: p["case_P1"] / 2 + slope * (x - p["case_x_body_ref"])

    r_rim = p["case_R1"] / 2
    x_bev0 = p["case_rim_cyl"]
    x_rim = p["case_E_rim"]
    r_bev1 = r_rim - (x_rim - x_bev0) * t(p["case_rim_bevel_angle"])
    r_g = p["case_groove_D"] / 2
    x_g1 = x_rim + p["case_groove_width"]
    # ramp (angle from axis) meets the tapered body line
    tr = t(p["case_groove_ramp_angle"])
    x_F = (x_g1 + (p["case_P1"] / 2 - slope * p["case_x_body_ref"] - r_g) / tr) / (1 - slope / tr)
    r_F = r_body(x_F)
    r_sh = p["case_P2"] / 2
    r_n = p["case_H"] / 2
    ts = t(p["case_shoulder_half_angle"])
    x_neck = p["case_x_shoulder"] + (r_sh - r_n) / ts
    x_datum = p["case_x_shoulder"] + (r_sh - p["case_datum_D"] / 2) / ts
    L3 = p["case_L3"]

    pts = [
        (0.0, 0.0),                 # A  axis at head
        (0.0, r_rim),               # B  rim edge at head
        (x_bev0, r_rim),            # B2 start of rim bevel
        (x_rim, r_bev1),            # C  rim front face (top)
        (x_rim, r_g),               # D  groove bottom start
        (x_g1, r_g),                # E  groove bottom end
        (x_F, r_F),                 # F  body start
        (p["case_x_shoulder"], r_sh),  # H shoulder start
        (x_neck, r_n),              # I  neck start
        (L3, r_n),                  # J  mouth
        (L3, 0.0),                  # K  axis at mouth
    ]

    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Build case envelope")

    # --- remove previous envelope ----------------------------------------
    old = [f for f in wp.Features if isinstance(f, NXOpen.Features.Revolve)]
    old += [l for l in wp.Lines]
    if old:
        s.UpdateManager.AddObjectsToDeleteList(old)
        s.UpdateManager.DoUpdate(mark)

    # --- profile + revolve -----------------------------------------------
    curves = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        curves.append(wp.Curves.CreateLine(NXOpen.Point3d(a[0], a[1], 0.0),
                                           NXOpen.Point3d(b[0], b[1], 0.0)))
    revolve(wp, curves)

    lw.WriteLine("Case envelope rebuilt (%d profile points)." % len(pts))
    lw.WriteLine("Neck start x       = %.3f mm (SAAMI 43.475)" % x_neck)
    lw.WriteLine("Datum D10.16 at x  = %.3f mm (HS 41.50)" % x_datum)
    lw.WriteLine("Body start x       = %.3f mm (CIP E 3.85)" % x_F)
    lw.WriteLine("Rim bevel ends r   = %.3f mm" % r_bev1)


def revolve(wp, curves):
    rb = wp.Features.CreateRevolveBuilder(NXOpen.Features.Feature.Null)
    rb.Limits.StartExtend.Value.RightHandSide = "0"
    rb.Limits.EndExtend.Value.RightHandSide = "360"
    rb.BooleanOperation.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    sec = wp.Sections.CreateSection(0.0095, 0.01, 0.5)
    rb.Section = sec
    sec.SetAllowedEntityTypes(NXOpen.Section.AllowTypes.OnlyCurves)
    rule = wp.ScRuleFactory.CreateRuleCurveDumb(curves)
    sec.AddToSection([rule], curves[0], NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                     NXOpen.Point3d(0.0, 0.0, 0.0), NXOpen.Section.Mode.Create, False)
    origin = wp.Points.CreatePoint(NXOpen.Point3d(0.0, 0.0, 0.0))
    direction = wp.Directions.CreateDirection(NXOpen.Point3d(0.0, 0.0, 0.0),
                                              NXOpen.Vector3d(1.0, 0.0, 0.0),
                                              NXOpen.SmartObject.UpdateOption.WithinModeling)
    rb.Axis = wp.Axes.CreateAxis(origin, direction,
                                 NXOpen.SmartObject.UpdateOption.WithinModeling)
    feat = rb.CommitFeature()
    rb.Destroy()
    return feat


if __name__ == "__main__":
    main()
