# NX journal: put the headspace datum circle into the part's reference sets,
# so drawing views (which show the MODEL reference set) display it.
import NXOpen


def main():
    s = NXOpen.Session.GetSession()
    wp = s.Parts.Work
    lw = s.ListingWindow
    lw.Open()
    arcs = [a for a in wp.Arcs if a.Name == "HEADSPACE_DATUM_D10_16"]
    if len(arcs) > 1:                      # keep one if the script ran twice
        s.UpdateManager.AddObjectsToDeleteList(arcs[1:])
        s.UpdateManager.DoUpdate(s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "dedupe"))
        arcs = arcs[:1]
    if not arcs:
        lw.WriteLine("Datum circle not found - run add_datum_circle.py first.")
        return
    for rs in wp.GetAllReferenceSets():
        rs.AddObjectsToReferenceSet(arcs)
        lw.WriteLine("Added to reference set: %s" % rs.Name)


if __name__ == "__main__":
    main()
