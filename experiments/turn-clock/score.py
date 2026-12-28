"""T-3212. Keep the onset denominator under every forecast revision."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import Inputs, FORK, S, assemble, stage, test_clocks


def fmt(x):
    return f"{float(x):+.6f}"


def table(label, turns, k, details=False, **options):
    if not turns:
        print(label, k, "empty")
        return
    groups, counts, reasons = defaultdict(list), Counter(), Counter()
    for c in turns:
        reason, pick = stage(c, k, **options)
        reasons[reason] += 1
        t = c.target
        counts[t] += 1
        old = int(t == "R")
        hit = int(t == pick)
        counts["switch"] += pick == "O"
        counts["won"] += hit > old
        counts["lost"] += hit < old
        counts["hit"] += hit
        active = "O" if c.counts[1] > c.counts[0] else "R"
        use = int(t == "O" and reason == "ok")
        timed = int(t == "O" and reason in ("ok", "prior"))
        groups[c.day].append((hit-old, use, timed, hit-int(t == active),
                              hit-int(t == c.follower)))
        counts["possible"] += use
        counts["timely"] += timed
        counts["activity"] += active == t
        counts["follower"] += c.follower == t
    days = [[mean(Q(row[i]) for row in rows) for i in range(5)] for rows in groups.values()]
    delta, best, timed, active, follower = map(mean, zip(*days))
    print(label, k, len(turns), len(days), reasons["ok"], counts["switch"],
          counts["won"], counts["lost"], counts["R"], counts["hit"],
          counts["possible"], counts["timely"], fmt(delta), fmt(best), fmt(timed),
          sum(day[0] > 0 for day in days), sum(day[1] > 0 for day in days))
    if details:
        print("  first R O X fourth tie none", *[counts[j] for j in
                                                ("R","O","X","fourth","tie","none")])
        print("  short deadline late prior usable",
              *[reasons[j] for j in ("short","deadline","late","prior","ok")])
        print("  conditional R or O", counts["R"]+counts["O"],
              "activity, last follower hits, day gain vs each",
              counts["activity"], counts["follower"], fmt(active), fmt(follower))
        print("  misses by target", sorted(Counter(c.target for c in turns
              if stage(c, k, **options)[1] != c.target).items()))


def compare(a, b, label):
    ap, bp = [{c.key: c for c in series} for series in (a, b)]
    assert len(ap) == len(a) and len(bp) == len(b)
    left = [c for c in a if c.key in bp]
    right = [bp[c.key] for c in left]
    print("paired", label, "common A-only B-only", len(left), len(a)-len(left), len(b)-len(left))
    print("target changes", sorted(Counter((c.target, e.target) for c,e in zip(left,right)
                                           if c.target != e.target).items()))
    print("first-time changes", sum(c.gap != e.gap for c,e in zip(left,right)))
    for k in (3, 5):
        for name, block in [("S19A",left), (label,right)]:
            table("paired-"+name, block, k)
        changes = Counter()
        for c, e in zip(left, right):
            (s,v), (t,w) = stage(c,k), stage(e,k)
            if (s=="ok") != (t=="ok"):
                changes[s,t] += 1
            if v != w:
                changes["choice"] += 1
        print("  usable and choice changes", k, dict(changes))
        stable = [(c, e) for c, e in zip(left, right)
                  if c.target == e.target and stage(c,k)[0] == stage(e,k)[0] == "ok"]
        print("  both usable, same outcome, different choice", len(stable),
              sum(stage(c,k)[1] != stage(e,k)[1] for c,e in stable))


def run(root):
    d = Inputs(root)
    a, b, singles = [assemble(d, rows, label=name) for name, rows in
                      (("S19A", d.a), ("S01", d.b), ("S01-drop-one", d.no_one))]
    print("label k N days usable switch won lost R-hits hits ceiling-N time-N "
          "day-gain ceiling time-ceiling positive-days possible-days")
    for name, seq in [("S19A",a), ("S01",b), ("S01-drop-one",singles)]:
        test_clocks(seq)
        for k in (3,5):
            table(name, seq, k, True)
            table(name+"-FORK", [c for c in seq if c.x.tag in FORK], k, True)
    for k in (3,5):
        for day in sorted({c.day for c in a}):
            table(day, [c for c in a if c.day == day], k, True)
            table("omit-"+day, [c for c in a if c.day != day], k)
        for wearer in sorted({c.wearer for c in a}):
            table("omit-ID-"+str(wearer), [c for c in a if c.wearer != wearer], k)
        fork = [c for c in a if c.x.tag in FORK]
        for tag in sorted(FORK):
            table(tag, [c for c in fork if c.x.tag == tag], k, True)
        for i, role in enumerate("XRO"):
            table("FORK-slot1-"+role, [c for c in fork if c.triple[i].slot == 1], k, True)
        table("FORK-1-absent", [c for c in fork if 1 not in {z.slot for z in c.triple}], k)
        table("FORK-candidate", [c for c in fork if 1 in (c.r.slot,c.o.slot)], k, True)
        for option in [{"lag":0},{"lag":300},{"early":True},{"mode":"span"},
                       {"mode":"sorted"},{"cheat":True}]:
            table(str(option), a, k, **option)
        print("  cheat: all prefixes eventually present but unavailable in time",
              sum(stage(c,k,cheat=True)[0]=="ok" and stage(c,k)[0]!="ok" for c in a))
        clean, last = [], {}
        for c in a:
            if c.x.block not in last or c.x.t-last[c.x.block] >= 4*S:
                clean.append(c)
                last[c.x.block] = c.x.t
        sizes = Counter(r.tag for r in d.a)
        keep = {min((t for t in d.days if d.days[t] == day), key=lambda t: (-sizes[t],t))
                for day in set(d.days.values())}
        for name, sub in [
                ("no-share",[c for c in a if c.clean]),
                ("no-copy",[c for c in a if not any(z.duplicate for z in c.triple)]),
                ("two-each",[c for c in a if min(c.counts)>=2]),
                ("new-X",[c for c in a if c.fresh]),
                ("one-view",[c for c in a if c.x.tag in keep]),
                ("separated",clean), ("span15",assemble(d,d.a,15)),
                ("span30",assemble(d,d.a,30))]:
            table(name, sub, k)
    both = [c for c in a if stage(c,3)[0] == stage(c,5)[0] == "ok"]
    for k in (3,5):
        table("both", both, k, True)
    print("correctness 3 then 5 on common usable", sorted(Counter(
          (int(stage(c,3)[1]==c.target), int(stage(c,5)[1]==c.target)) for c in both).items()))
    for seq, name in [(b,"S01"), (singles,"S01-drop-one")]:
        compare(a,seq,name)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
