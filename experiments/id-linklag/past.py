"""Prior-anchor diagnostic on the retrospective four-mark mandatory chain."""
import csv
from contextlib import redirect_stdout
from decimal import Decimal
import io
from pathlib import Path
import runpy
from statistics import median
import sys

F = runpy.run_path(str(Path(__file__).resolve().parents[1]/"coda-sequence-links"/"four_marks.py"))


def check(edge, forced, times):
    def lag(pair):
        a,b = pair
        return times[b]-times[a]

    t = times[edge[0]]
    neighbors = sorted(forced-{edge}, key=lambda z:(abs(times[z[0]]-t),times[z[0]]))
    prior = [p for p in neighbors if times[p[0]] < t]

    def accept(seq):
        if len(seq) < 3:
            return None
        return abs(lag(edge)-median(map(lag,seq[:3]))) <= Decimal(".100")
    return accept(neighbors),accept(prior)


def targeted(edges, refs, times, side):
    owner = {e[1-side]:e[side] for e in refs}
    for ref in sorted(refs):
        query,partner = ref[side],ref[1-side]
        for rival in sorted(edges):
            if rival == ref or rival[side]!=query or rival[1-side] not in owner:
                continue
            drop = {partner,owner[rival[1-side]]}
            kept = {e for e in edges if drop.isdisjoint(e)}
            forced = F["ordered"](kept,times).forced
            yield query, check(rival,forced,times) if rival in forced else None


def summary(trials):
    forced = [(q,p) for q,p in trials if p is not None]
    counts = [len(trials),len({q for q,_ in trials}),len(forced),len({q for q,_ in forced})]
    for i in [0,1]:
        counts.extend([sum(p[i] is None for q,p in forced),sum(p[i] is False for q,p in forced),
                       sum(p[i] is True for q,p in forced),len({q for q,p in forced if p[i]})])
    counts.extend([sum(bool(a) and not b for q,(a,b) in forced),
                   sum(bool(b) and not a for q,(a,b) in forced)])
    return counts


def main(path):
    with redirect_stdout(io.StringIO()):
        rows,refs,_,_ = F["panel"].rebuild(path)
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(("date_ordinal panel trials queries forced forced_queries "
                  "near_short near_reject near_pass near_queries past_short past_reject past_pass "
                  "past_queries near_only past_only").split())
    pool = {k:[] for k in ("reference","unlisted","loss_A","loss_B")}
    for d,tag in enumerate(F["DAYS"],1):
        graphs,ref,_ = F["gates"](rows,refs,tag)
        times = {i:r.start for i,r in rows.items() if r.tag[:-1]==tag}
        edges = set(graphs["four"])
        forced = F["ordered"](edges,times).forced
        for k,roster in [("reference",ref),("unlisted",edges-ref)]:
            data = [(e[0],check(e,forced,times) if e in forced else None) for e in roster]
            pool[k].extend(data)
            out.writerow([d,k,*summary(data)])
        for side,k in enumerate(("loss_A","loss_B")):
            data = list(targeted(edges,ref,times,side))
            pool[k].extend(data)
            out.writerow([d,k,*summary(data)])
    for k,data in pool.items():
        counts = summary(data)
        if k.startswith("loss"):
            assert (counts[0],counts[2]) == (24,3)
        if k=="reference":
            assert (counts[0],counts[2]) == (366,330)
        out.writerow(["all",k,*counts])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
