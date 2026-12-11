# NX journal: cartridge-in-chamber assembly, seated on the headspace datum.
# Run in NX: Tools > Journal > Play. Creates and saves assembly_762x51.prt.
#
# Both parts are modelled with X = bore axis and X = 0 at the case head /
# breech face. The cartridge headspaces on the shoulder, so it is placed where
# its datum (D10.16) touches the chamber datum:
#     case head position  x = chamber_HS - case_HS
# With MAX cartridge (41.50) and MIN chamber (41.40) this is -0.10 mm:
# the case head stands 0.10 mm proud of the breech face -> the bolt cannot
# close. This is the worst-case interference found in the stack-up (chain 1).
import os
import NXOpen
import NXOpen.Assemblies

HERE = os.path.dirname(os.path.abspath(__file__))
ASM = os.path.join(HERE, "assembly_762x51.prt")
CASE = os.path.join(HERE, "case_762x51.prt")
CHAMBER = os.path.join(HERE, "chamber_762x51.prt")

CASE_HS = 41.50      # max cartridge headspace (SAAMI 1.634)
CHAMBER_HS = 41.40   # min chamber headspace (SAAMI 1.630)


def identity():
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = 1.0, 0.0, 0.0
    m.Yx, m.Yy, m.Yz = 0.0, 1.0, 0.0
    m.Zx, m.Zy, m.Zz = 0.0, 0.0, 1.0
    return m


def main():
    s = NXOpen.Session.GetSession()
    lw = s.ListingWindow
    lw.Open()

    # The case part may have been saved outside the project: move a copy in.
    for prt in s.Parts:
        if prt.Leaf.lower() == "case_762x51" and os.path.normcase(prt.FullPath) != os.path.normcase(CASE):
            lw.WriteLine("Case part found at %s -> saving copy to cad/" % prt.FullPath)
            prt.SaveAs(CASE)

    wp = s.Parts.NewDisplay(ASM, NXOpen.Part.Units.Millimeters)
    asm = wp.ComponentAssembly

    x_case = CHAMBER_HS - CASE_HS
    chamber, _ = asm.AddComponent(CHAMBER, "Entire Part", "CHAMBER",
                                  NXOpen.Point3d(0.0, 0.0, 0.0), identity(), -1)
    case, _ = asm.AddComponent(CASE, "Entire Part", "CASE",
                               NXOpen.Point3d(x_case, 0.0, 0.0), identity(), -1)

    wp.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)

    lw.WriteLine("Assembly saved: %s" % ASM)
    lw.WriteLine("Case head position x = %+.3f mm (negative = proud of breech face)" % x_case)
    lw.WriteLine("Worst case: MAX cartridge HS %.2f in MIN chamber HS %.2f" % (CASE_HS, CHAMBER_HS))


if __name__ == "__main__":
    main()
