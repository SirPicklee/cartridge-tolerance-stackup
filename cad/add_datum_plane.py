# NX journal: fixed datum plane normal to the axis at the headspace datum
# (x where the 20 deg shoulder has D10.16). Used as the tool for Divide Face.
import math
import NXOpen


def main():
    s = NXOpen.Session.GetSession()
    wp = s.Parts.Work
    lw = s.ListingWindow
    lw.Open()
    ex = lambda n: wp.Expressions.FindObject(n).Value
    x = ex("case_x_shoulder") + (ex("case_P2") / 2 - ex("case_datum_D") / 2) / \
        math.tan(math.radians(ex("case_shoulder_half_angle")))
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = 0.0, 1.0, 0.0
    m.Yx, m.Yy, m.Yz = 0.0, 0.0, 1.0
    m.Zx, m.Zy, m.Zz = 1.0, 0.0, 0.0
    s.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Headspace datum plane")
    dp = wp.Datums.CreateFixedDatumPlane(NXOpen.Point3d(x, 0.0, 0.0), m)
    dp.SetName("HEADSPACE_DATUM_PLANE")
    lw.WriteLine("Datum plane created at x = %.3f mm" % x)


if __name__ == "__main__":
    main()
