# NX journal: fills the SELECTED (empty) feature control frame.
# Use when the Feature Control Frame ribbon tab is not available.
#
# 1. Click the empty frame once on the drawing (it turns orange).
# 2. Tools > Journal > Play, choose this file.
# 3. In "Enter Journal Arguments" type e.g.:   runout 0.08 A
#    or:  profile 0.10 A B      or:  perpendicularity 0.05 A
# 4. Run.
import sys
import NXOpen
import NXOpen.Annotations
import NXOpen.UF

CHAR = {
    "runout": "CircularRunout",
    "profile": "ProfileOfASurface",
    "perpendicularity": "Perpendicularity",
}


def main():
    s = NXOpen.Session.GetSession()
    wp = s.Parts.Work
    lw = s.ListingWindow
    lw.Open()

    args = " ".join(sys.argv[1:]).split()
    lw.WriteLine("argv: %r" % (sys.argv,))
    if len(args) < 2 or args[0].lower() not in CHAR:
        lw.WriteLine("Arguments needed, e.g.:  runout 0.08 A   |  profile 0.10 A B  |  perpendicularity 0.05 A")
        return
    kind, tol, datums = args[0].lower(), args[1], args[2:5]

    sel = NXOpen.UI.GetUI().SelectionManager
    if sel.GetNumSelectedObjects() < 1:
        lw.WriteLine("Select the empty feature control frame first (one click), then run again.")
        return
    fcf = sel.GetSelectedTaggedObject(0)
    lw.WriteLine("Selected: %s" % type(fcf).__name__)

    s.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Fill FCF")
    b = wp.Annotations.CreateDraftingFeatureControlFrameBuilder(fcf)
    try:
        b.Characteristic = getattr(NXOpen.Annotations.FeatureControlFrameBuilder.FcfCharacteristic,
                                   CHAR[kind])
        b.FrameStyle = NXOpen.Annotations.FeatureControlFrameBuilder.FcfFrameStyle.SingleFrame
        data = b.FeatureControlFrameDataList
        if data.Length > 0:
            d = data.FindItem(0)
        else:
            d = wp.Annotations.CreateFeatureControlFrameDataBuilder()
            data.Append(d)
        d.ToleranceValue = tol
        refs = [d.PrimaryDatumReference, d.SecondaryDatumReference, d.TertiaryDatumReference]
        for ref, letter in zip(refs, datums):
            ref.Letter = letter.upper()
        b.Commit()
        lw.WriteLine("Done: %s %s %s" % (CHAR[kind], tol, " ".join(datums).upper()))
    except Exception as e:
        lw.WriteLine("Error: %s" % e)
    finally:
        b.Destroy()


if __name__ == "__main__":
    main()
