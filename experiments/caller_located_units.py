"""Post hoc after the second independent review (25 December 2026): units behind
the counts of the caller-located papers screen.

Reads only the dataset-viewer pages that caller_located_watkins.py cached in
OUTDIR (run it first with --all-rows; the search-endpoint counts also need the
default run). No network, no audio. Prints counts and cut numbers only: no note
text, because the WHOI terms forbid reposting the catalogue metadata.

    python3 -I experiments/caller_located_units.py OUTDIR

The selection rules are imported unchanged from caller_located_watkins.py.
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caller_located_watkins as w  # noqa: E402  (frozen screen: rules reused, not changed)

# Storage line in the notes: the cut's CD location. Matched only to separate it
# from other uses of the term `locat`; not printed.
STORAGE = re.compile(r"\blocated on cd\b")


def load(outdir, prefix):
    recs = {}
    for path in sorted(glob.glob(os.path.join(outdir, prefix + "-[0-9][0-9][0-9][0-9][0-9]*.json"))):
        if ".part-" in path:
            continue
        with open(path) as f:
            for x in json.load(f)["rows"]:
                recs.setdefault(x["row"]["record_number"], x["row"])
    return list(recs.values())


def physeter(rows):
    out = []
    for r in rows:
        codes = [g.get("species_code") for g in (r.get("animal") or {}).get("genus") or []]
        if "BA2A" in codes:
            out.append(r)
    return out


def units(label, rows):
    tape = lambda r: r["record_number"][:5]
    dated = [r for r in rows if (r.get("observation_date") or "")[:10]]
    undated = [r for r in rows if not (r.get("observation_date") or "")[:10]]
    days = {r["observation_date"][:10] for r in dated}
    notes = {(tape(r), r.get("note") or "") for r in rows}
    print("%-34s cuts %5d | tapes %3d | dated days %3d | undated: %d tapes, %d cuts | "
          "distinct (tape, note) %3d"
          % (label, len(rows), len({tape(r) for r in rows}), len(days),
             len({tape(r) for r in undated}), len(undated), len(notes)))


def split(rows):
    kept = [r for r in rows if r["record_number"][:5] not in w.EXCLUDED_TAPES]
    coda = [r for r in kept if w.is_coda_cut(r.get("note") or "")]
    flagged = [r for r in coda if w.terms_in(r.get("note") or "")]
    return kept, coda, flagged


def main():
    outdir = sys.argv[1]
    for prefix, name in (("hf-search", "search endpoint"), ("hf-rows", "all rows")):
        rows = load(outdir, prefix)
        if not rows:
            print("%s: no cached pages in OUTDIR" % name)
            continue
        phys = physeter(rows)
        kept, coda, flagged = split(phys)
        print("== %s (%d unique records)" % (name, len(rows)))
        units("Physeter cuts", phys)
        units("after dropping 91003, 91012", kept)
        units("coda cuts", coda)
        units("coda cuts with a term", flagged)
        years = sorted({(r.get("observation_date") or "")[:4] for r in rows} - {""})
        print("observation years present: %s to %s" % (years[0], years[-1]))
        if prefix != "hf-rows":
            continue
        t90 = [r for r in rows if r["record_number"].startswith("90")]
        print("cuts on 1990 tapes (90xxx, any species): %d on %d tapes; dated 1990: %d; undated: %d"
              % (len(t90), len({r["record_number"][:5] for r in t90}),
                 sum((r.get("observation_date") or "")[:4] == "1990" for r in t90),
                 sum(not (r.get("observation_date") or "")[:4] for r in t90)))
        t63 = ("90007", "90008", "90009", "90011", "90033", "90039")
        print("  of them on the six T-63 tapes: %s"
              % " ".join("%s:%d" % (t, sum(r["record_number"][:5] == t for r in t90)) for t in t63))
        dropped = [r for r in phys if r["record_number"][:5] in w.EXCLUDED_TAPES]
        for t in w.EXCLUDED_TAPES:
            d = [r for r in dropped if r["record_number"][:5] == t]
            print("dropped tape %s: %d cuts, %d coda cuts, dates %s"
                  % (t, len(d), sum(w.is_coda_cut(r.get("note") or "") for r in d),
                     " ".join(sorted({(r.get("observation_date") or "")[:10] for r in d}))))
        low = lambda r: (r.get("note") or "").lower()
        locat = [r for r in coda if "locat" in low(r)]
        storage_only = [r for r in locat if "locat" not in STORAGE.sub("", low(r))]
        print("coda cuts whose note contains 'locat': %d; 'locat' only in the CD storage line: %d"
              % (len(locat), len(storage_only)))
        localiz = [r for r in coda if "localiz" in low(r)]
        print("coda cuts whose note contains 'localiz' (not matched by 'locat'): %d" % len(localiz))
        only_locat = [r for r in flagged if w.terms_in(r["note"]) == ["locat"]]
        print("flagged only by 'locat': %d cuts on %d tapes, %d of them with 'localiz'"
              % (len(only_locat), len({r["record_number"][:5] for r in only_locat}),
                 sum("localiz" in low(r) for r in only_locat)))
        unflagged = [r for r in coda if not w.terms_in(r.get("note") or "")]
        units("unflagged coda cuts", unflagged)
        tapes = {}
        for r in coda:
            tapes.setdefault(r["record_number"][:5], [0, 0])
            tapes[r["record_number"][:5]][0] += 1
            tapes[r["record_number"][:5]][1] += r in flagged
        print("coda cuts by tape (tape: coda cuts / flagged):")
        print("  " + " ".join("%s:%d/%d" % (t, n, f) for t, (n, f) in sorted(tapes.items())))


if __name__ == "__main__":
    main()
