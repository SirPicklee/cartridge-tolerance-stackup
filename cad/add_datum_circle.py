# NX journal: adds the headspace datum circle (D10.16 on the shoulder) to the case.
# Run with case_762x51.prt displayed: Tools > Journal > Play.
# In the drawing it appears as a short vertical line on the shoulder:
# dimension from the case head face to this line -> 41.50 (headspace).
import math
import NXOpen


def main():
    s = NXOpen.Session.GetSession()
    wp = s.Parts.Work
    lw = s.ListingWindow
    lw.Open()

    ex = lambda n: wp.Expressions.FindObject(n).Value
    xsh, P2 = ex("case_x_shoulder"), ex("case_P2")
    ang, D = ex("case_shoulder_half_angle"), ex("case_datum_D")
    x = xsh + (P2 / 2 - D / 2) / math.tan(math.radians(ang))

    s.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Headspace datum circle")

    # circle in the plane x = const, centred on the axis
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = 0.0, 1.0, 0.0    # circle X axis -> global Y
    m.Yx, m.Yy, m.Yz = 0.0, 0.0, 1.0    # circle Y axis -> global Z
    m.Zx, m.Zy, m.Zz = 1.0, 0.0, 0.0    # normal       -> global X
    mtx = wp.NXMatrices.Create(m)
    arc = wp.Curves.CreateArc(NXOpen.Point3d(x, 0.0, 0.0), mtx, D / 2, 0.0, 2 * math.pi)
    arc.SetName("HEADSPACE_DATUM_D10_16")

    lw.WriteLine("Headspace datum circle D%.2f created at x = %.3f mm" % (D, x))
    lw.WriteLine("Now: Update Views in the drawing, then dimension head face -> this line.")


if __name__ == "__main__":
    main()
