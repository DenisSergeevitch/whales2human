"""T-1527. Timing diagnostic using only McCowan et al.'s pinned Zenodo log."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
from statistics import mean
import subprocess

SHA = "5b7462f2e146e5164b1ab44c4814609e1fdaa6a9ede9d3b806b1f9798fab6559"


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected Zenodo 8247515 TimelineOfInteraction.pdf")
    s = subprocess.check_output(["pdftotext", "-layout", str(path.resolve()), "-"], text=True)
    first, last = s.split("Respiratory Blows")
    left = [r.split() for r in first.splitlines() if r.strip().startswith("11:")]
    right = re.findall(r"\b(\d{1,2}):(\d\d)\s*$", last, re.M)
    if len(left) != 82 or len(right) != 82:
        raise ValueError("Check layout extraction against the four PDF pages")
    hydro, wall = {}, {}
    for fields, (m, sec) in zip(left, right, strict=True):
        if len(fields) == 1:
            continue
        clock, name, flag = fields
        if name in hydro or flag not in ("Y","N"):
            raise ValueError(fields)
        hydro[name] = 60*int(m) + int(sec)
        parts = list(map(int, clock.split(":")))
        if len(parts) == 3:
            wall[name] = (parts[1]-16)*60 + parts[2]
    expected = {role+str(i+1) for role,n in (("T",36),("E",38)) for i in range(n)}
    if set(hydro) != expected or set(wall) != expected - {"T33"}:
        raise ValueError("Labels or time precision changed")
    return hydro, wall


def compare(events, role, horizon, blocks=False):
    """Integer seconds from the first to last documented call, both included."""
    start = min(events.values())
    span = max(events.values()) - start + 1
    width = 300 if blocks else span
    usable = span//width * width
    targets, cues, dropped = set(), {}, []
    for name, t in events.items():
        dt = t-start
        if name[0] != role:
            if dt < usable:
                targets.add(dt)
        elif dt < usable and dt % width + horizon < width:
            cues[name] = dt
        else:
            dropped.append(name)

    def hits(shift):
        moved = {(t//width)*width+(t+shift)%width for t in targets}
        return [k for k,t in cues.items() if any(t+d in moved for d in range(1,horizon+1))]

    observed = hits(0)
    null = sorted(len(hits(i)) for i in range(1, width))
    # Nearest ranks, whole counts. Exclude the zero shift from every comparison.
    low = null[(25*len(null)-1)//1000]
    high = null[(975*len(null)-1)//1000]
    tail = sum(x >= len(observed) for x in null)
    if not cues:
        raise ValueError("No complete windows")
    return (len(observed),len(cues),mean(null),low,high,tail,len(null),
            [k for k in cues if k not in observed], dropped)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    hydro,wall = read(parser.parse_args().pdf)
    print("Clocks >3s apart", [k for k in wall if abs(hydro[k]-wall[k])>3])
    # Post hoc sensitivity only. Substitute rounded template positions for
    # the two gross discrepancies. Retain the literal primary count.
    approx = dict(hydro, E9=402, E28=847)
    for label, marks in [("A",hydro),("wall",wall),("approx",approx)]:
        print(label,"ties",[(k,q) for k,t in marks.items() for q,u in marks.items()
                             if k.startswith("E") and q.startswith("T") and t==u])
        for h in (10,5,15):
            for blocks in (False,True):
                for source in "ET":
                    hit,n,ref,lo,hi,num,den,miss,omit = compare(marks,source,h,blocks)
                    print(label, "block" if blocks else "whole", h, source,
                          f"{hit}/{n} mean {ref:.3f} [{lo},{hi}] tail {num}/{den}")
                    if h == 10 and not blocks:
                        print("Miss", *miss, "Excluded", *omit)


if __name__ == "__main__":
    main()
