# NX journal: 7.62x51 / .308 Win chamber (minimum chamber) as a barrel stub.
# Source: SAAMI Z299.4, 308 WIN chamber drawing (rev. 06/03/2022).
# Run in NX: Tools > Journal > Play  (any part open). Creates and saves
# chamber_762x51.prt next to this script. Rifling grooves are not modelled:
# the bore is a plain cylinder at land diameter (.300).
import math
import os
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities

HERE = os.path.dirname(os.path.abspath(__file__))
PART = os.path.join(HERE, "chamber_762x51.prt")

PARAMS = [
    ("ch_R_breech", 12.035, "MilliMeter", "dia at breech face .4738"),
    ("ch_P1", 11.974, "MilliMeter", "body dia .4714 at .200"),
    ("ch_x_body_ref", 5.08, "MilliMeter", ".200 B"),
    ("ch_P2", 11.561, "MilliMeter", "shoulder start dia .4551"),
    ("ch_x_shoulder", 39.478, "MilliMeter", "1.5542"),
    ("ch_shoulder_half_angle", 20.0, "Degrees", "20 B"),
    ("ch_HS", 41.40, "MilliMeter", "headspace min 1.630"),
    ("ch_datum_D", 10.16, "MilliMeter", "headspace datum .400"),
    ("ch_H_rear", 8.793, "MilliMeter", "neck dia at rear .3462"),
    ("ch_H_front", 8.740, "MilliMeter", "neck dia at front .3442"),
    ("ch_L3", 51.44, "MilliMeter", "chamber length 2.025"),
    ("ch_mouth_angle", 35.717, "Degrees", "neck-to-throat 35 43'"),
    ("ch_throat_D", 7.87, "MilliMeter", "throat .310 CYL"),
    ("ch_x_leade", 54.326, "MilliMeter", "start of leade 2.1388"),
    ("ch_leade_angle", 1.75, "Degrees", "leade 1 45' (half angle)"),
    ("ch_bore_D", 7.62, "MilliMeter", "bore (land) .300"),
    ("stub_length", 70.0, "MilliMeter", "barrel stub length (modelling choice)"),
    ("stub_OD", 30.0, "MilliMeter", "barrel stub outer dia (modelling choice)"),
]


def main():
    s = NXOpen.Session.GetSession()
    lw = s.ListingWindow
    lw.Open()

    wp = s.Parts.NewDisplay(PART, NXOpen.Part.Units.Millimeters)

    def param(name, value, unit):
        try:
            wp.Expressions.CreateWithUnits("%s=%r" % (name, value),
                                           wp.UnitCollection.FindObject(unit))
        except Exception:
            pass
        return value

    p = {n: param(n, v, u) for n, v, u, _ in PARAMS}
    t = lambda deg: math.tan(math.radians(deg))

    r_br = p["ch_R_breech"] / 2
    r_sh = p["ch_P2"] / 2
    r_n0 = p["ch_H_rear"] / 2
    r_n1 = p["ch_H_front"] / 2
    ts = t(p["ch_shoulder_half_angle"])
    x_neck = p["ch_x_shoulder"] + (r_sh - r_n0) / ts
    x_datum = p["ch_x_shoulder"] + (r_sh - p["ch_datum_D"] / 2) / ts
    r_th = p["ch_throat_D"] / 2
    x_th = p["ch_L3"] + (r_n1 - r_th) / t(p["ch_mouth_angle"])
    r_b = p["ch_bore_D"] / 2
    x_bore = p["ch_x_leade"] + (r_th - r_b) / t(p["ch_leade_angle"])
    Ls, Ro = p["stub_length"], p["stub_OD"] / 2
    # body taper check: radius at .200 from breech-face dia and shoulder dia
    slope = (r_sh - r_br) / p["ch_x_shoulder"]
    r_ref = r_br + slope * p["ch_x_body_ref"]

    # closed region between chamber/bore and the stub OD (revolved -> barrel stub)
    pts = [
        (0.0, r_br),                 # breech face, chamber edge
        (p["ch_x_shoulder"], r_sh),  # body taper end / shoulder start
        (x_neck, r_n0),              # shoulder end / neck start
        (p["ch_L3"], r_n1),          # end of neck (case mouth seat)
        (x_th, r_th),                # throat start
        (p["ch_x_leade"], r_th),     # throat end / leade start
        (x_bore, r_b),               # leade end / bore start
        (Ls, r_b),                   # muzzle end of stub, bore
        (Ls, Ro),                    # stub OD front
        (0.0, Ro),                   # stub OD rear
    ]

    s.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Build chamber")
    curves = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        curves.append(wp.Curves.CreateLine(NXOpen.Point3d(a[0], a[1], 0.0),
                                           NXOpen.Point3d(b[0], b[1], 0.0)))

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
    rb.CommitFeature()
    rb.Destroy()

    wp.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)

    lw.WriteLine("Chamber stub created and saved: %s" % PART)
    lw.WriteLine("Neck start x      = %.3f mm (SAAMI 43.279)" % x_neck)
    lw.WriteLine("Datum D10.16 at x = %.3f mm (HS min 41.40)" % x_datum)
    lw.WriteLine("Throat start x    = %.3f mm (SAAMI 52.039)" % x_th)
    lw.WriteLine("Bore start x      = %.3f mm (SAAMI 58.482)" % x_bore)
    lw.WriteLine("Body dia at .200  = %.3f mm (SAAMI 11.974)" % (2 * r_ref))


if __name__ == "__main__":
    main()
