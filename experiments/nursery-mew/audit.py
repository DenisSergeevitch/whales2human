"""Reproduce the film cross-check, not an acoustic classification or a test of intent.
Input: the original 2023 nursing PDF. Requires pdftotext (Poppler) and PyMuPDF.
The checks run with or without Python optimization. Prints derived summaries only.
"""
import argparse
import hashlib
import re
import subprocess
from collections import Counter
from pathlib import Path

import fitz

EXPECTED = "23b02be5f3fde2b41ca7437d6708f29af1fcdfebb6207e6cba1f4f72d051a7f3"
LANDSCAPE = "3492c5d8184bfea3c84e26cd82d7c890430830779e86e67ea7604a08f7f8898a"
YEAR = re.compile(r"20[12]\d")
CLOCK = re.compile(r"(\d?\d)[:h](\d\d)([ap])m", re.I)


def minutes(s):
    m = CLOCK.fullmatch(s)
    if not m:
        raise ValueError(f"unreadable clock: {s}")
    h, mm, half = m.groups()
    if not (1 <= int(h) <= 12 and 0 <= int(mm) < 60):
        raise ValueError(f"invalid 12-hour time: {s}")
    return (int(h) % 12 + 12 * (half.lower() == "p")) * 60 + int(mm)


def norm(s):
    return " ".join(s.upper().split())


def two_parses(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest not in (EXPECTED, LANDSCAPE):
        raise ValueError("not a pinned journal PDF")
    # Tables on PDF pages 24-27 are turned sideways. The printed year identifies
    # a row; column limits are in native PDF coordinates, specified for this hash.
    columns = [(680,710),(652,675),(510,627),(420,511),(355,420),(309,351),
               (281,310),(226,282),(199,226),(159,199),(131,158)]
    coord = []
    with fitz.open(path) as doc:
        for page in list(doc)[23:27]:
            words = page.get_text("words")
            # The publisher's second PDF has landscape-oriented supplement pages.
            if digest == LANDSCAPE:
                cols = [(70,101),(102,141),(142,278),(279,380),(381,449),(450,510),
                        (511,539),(540,592),(593,640),(641,683),(684,730)]
                years = sorted((w for w in words if YEAR.fullmatch(w[4]) and 70<w[0]<101),
                               key=lambda w:w[1])
                for yr in years:
                    row = sorted((w for w in words if abs(w[1]-yr[1])<1.6),key=lambda w:w[0])
                    coord.append(tuple(norm(" ".join(w[4] for w in row if lo<w[0]<hi))
                                       for lo,hi in cols))
                continue
            for y in (w for w in words if YEAR.fullmatch(w[4]) and 680<w[1]<710):
                row = sorted((w for w in words if abs(w[0]-y[0])<1.6),key=lambda w:-w[1])
                coord.append(tuple(norm(" ".join(w[4] for w in row if lo<w[1]<hi))
                                   for lo,hi in columns))
    # Independent Poppler layout reconstruction: no image coordinates.
    printed = subprocess.check_output(
        ["pdftotext","-layout","-f","24","-l","27",str(path),"-"],text=True)
    layout = []
    for line in printed.splitlines():
        if re.match(r"^\s*20[12]\d\s+\d\d\s+\d\d\s",line):
            fields = re.split(" {2,}",line.strip())
            if fields[5] not in ("maternal","allonursing"):
                raise ValueError("unrecognized table layout")
            if fields[7].lower()!="morning" and not CLOCK.fullmatch(fields[7]):
                fields.insert(7,"")
            layout.append(tuple(map(norm,fields+[""]*(11-len(fields)))))
    if len(coord)!=127 or coord!=layout:
        raise ValueError("the two extractions disagree")
    return coord


def shifts(rows, margin, overlap):
    # Source times are minute-resolution. Delta carries film clock to diary clock.
    def included(row, delta, left, right):
        at = (minutes(row[7]) + delta)*60
        return at < (right+margin)*60 and (
            at+int(row[8]) > (left-margin)*60 if overlap else at >= (left-margin)*60)
    fitting=[]; counts=Counter()
    for delta in range(-120,121):
        prior = [r for r in rows if included(r,delta,521,550)]
        if not any(a[3]=="MYSTÈRE" and b[3]=="YUKIMI" and minutes(a[7])<minutes(b[7])
                   for a in prior for b in prior):
            continue
        fitting.append(delta)
        seen = [r for r in rows if r[3]=="GERMINE" and included(r,delta,590,610)]
        counts["vertical_0958_only"] += [r[7] for r in seen if r[4]=="VERTICAL STATIC"]==["09H58AM"]
        counts["1010_time_only"] += any(minutes(r[7])==610 for r in seen)
    return fitting,counts


def offset_counterexample(rows):
    # Positive overlap, never mere endpoint contact. Delta carries film to diary seconds.
    def bounds(r, left, right):
        at = minutes(r[7])*60
        return left*60-at-int(r[8]), right*60-at
    early = [(r[3], *bounds(r, 521, 550)) for r in rows if r[3] != "GERMINE"]
    m, = [(lo,hi) for who,lo,hi in early if who == "MYSTÈRE"]
    pairs = sorted((max(m[0],lo),min(m[1],hi)) for who,lo,hi in early if who == "YUKIMI")
    if len(pairs) != 2 or pairs[1][0] >= pairs[0][1]:
        raise ValueError("the two calibration intervals are not an overlapping union")
    lo, hi = pairs[0][0], max(end for _,end in pairs)
    target, = [r for r in rows if r[3] == "GERMINE" and r[4] == "VERTICAL STATIC"]
    tlo, thi = bounds(target,590,610)
    if (lo,hi,tlo,thi) != (-905,180,-907,720):
        raise ValueError("continuous point-stamp clock bounds changed")
    # Earlier diary entries on the minute, later entry at +10 s, same printed minutes.
    off = -900
    good = [who for who,a,b in early if a < off < b]
    end = minutes(target[7])*60 + off + int(target[8])
    if not {"MYSTÈRE","YUKIMI"} <= set(good) or end != 9*3600+50*60+7 or end >= 590*60+10:
        raise ValueError("the within-minute counterexample failed")
    print("Exact-minute continuous offset: (-905, 180) seconds; target lower bound -907 (2 s margin).")
    print("At -900 s both earlier caregivers fit, but the vertical film ends 09:50:07: a 09:50:10 diary start misses it.")

    # Stronger test of behavior alone: either of two separate films of the SAME pair.
    # A film containing S active seconds may put them anywhere in its D-second span.
    # To force k of those inside the diary, the time intersection must be >= D-S+k.
    # With independent ±j timing errors the worst field interval narrows at both ends,
    # and either film may move j more. The early feasible interval instead grows by 2j.
    j, k = 30, 3
    windows = []
    for r in rows:
        if r[3] != "GERMINE":
            continue
        t, d, s = 60*minutes(r[7]), int(r[8]), int(r[9])
        if not (k <= s <= d):
            raise ValueError("invalid active-duration bound")
        windows.append((590*60-t-s+k+2*j, 610*60-t-d+s-k-2*j))
    a, b = sorted(windows)
    if a[0] > lo-2*j or a[1] < b[0] or b[1] < hi+2*j:
        raise ValueError("film pair does not cover the full possible clock range")
    print("Conditional on the earlier caregiver matches, the two films together force >=3 s "
          "of active sucking in the 20-min diary block at ±30 s per stamp; not at the mew.")

    # Actual counterexample when uncertainty is larger. Admit the earliest common
    # appointments with a broad diary, but put later active seconds at each film's end.
    j, delta = 48, 275
    eligible = {r[3] for r in rows if r[3] != "GERMINE"
                and minutes(r[7])*60+delta-j < 550*60+j
                and minutes(r[7])*60+delta-j+int(r[8]) > 521*60-j}
    later = [(minutes(r[7])*60+delta+j+int(r[8])-int(r[9])) for r in rows if r[3]=="GERMINE"]
    if eligible != {"MYSTÈRE", "YUKIMI"} or len(later)!=2 or min(later)<610*60-j:
        raise ValueError("the ±48 s counterexample failed")


ROLES = ("MATERNAL", "ALLONURSING")
PRINTED_ROW = re.compile(r"(?:^|\s)([123])\s+(\d+)\s+(\d+)\s+([yn-])\s*$")
# In the printed text the posture labels are centered vertically on multirow
# groups. These are the first left-column rows under the three printed dividers.
GROUP_START = {
    (7, ("1", "52", "8", "y")): "STATIC",
    (8, ("1", "60", "9", "y")): "SLOW SWIM",
    (8, ("2", "30", "9", "y")): "SWIM",
}




def main_native(path):
    landscape = hashlib.sha256(path.read_bytes()).hexdigest() == LANDSCAPE
    result = []
    with fitz.open(path) as doc:
        for index in (6, 7):
            page = doc[index]
            words = page.get_text("words")
            lines = (shape["rect"] for shape in page.get_drawings())
            dividers = sorted({round(r.y0, 1) for r in lines
                               if r.width > 4 and r.height < 1.6
                               and r.x0 < (100 if landscape else 134) and r.x1 > 113})
            if landscape:
                expected = [113.5, 129.0, 171.0, 602.2] if index == 6 else [72.0, 163.5, 356.1]
                roles = ((140, 315), (340, 515))
                ylo, yhi = (171, 700) if index == 6 else (72, 517)
            else:
                expected = [162.7, 176.9, 215.2, 609.0] if index == 6 else [124.8, 208.4, 384.3]
                roles = ((145, 300), (326, 480))
                ylo, yhi = (215, 710) if index == 6 else (125, 530)
            if dividers != expected:
                raise ValueError(f"Table 2 posture dividers changed on page {index+1}")
            for role, (xlo, xhi) in zip(ROLES, roles):
                for x, y, _, _, token, *_ in words:
                    if not (xlo <= x < xlo+10 and token in ("1", "2", "3")):
                        continue
                    if not (ylo <= y < yhi):
                        continue
                    cells = sorted((w[0], w[4].upper()) for w in words
                                   if xlo <= w[0] < xhi and abs(w[1]-y) < 1.9)
                    if len(cells) != 4:
                        raise ValueError("unexpected number of Table 2 columns")
                    if index == 6:
                        pose = "VERTICAL STATIC" if y < dividers[-1] else "STATIC"
                    elif y < dividers[1]:
                        pose = "STATIC"
                    else:
                        pose = "SLOW SWIM" if y < dividers[2] else "SWIM"
                    result.append((role, pose, *(v for _, v in cells)))
    return result


def main_printed(path):
    result, changes = [], Counter()
    for page in (7, 8):
        text = subprocess.check_output(
            ["pdftotext", "-layout", "-f", str(page), "-l", str(page), str(path), "-"],
            text=True,
        )
        pose = "VERTICAL STATIC" if page == 7 else "STATIC"
        for line in text.splitlines():
            left, right = PRINTED_ROW.search(line[:65]), PRINTED_ROW.search(line[65:])
            key = (page, left.groups()) if left else None
            if key in GROUP_START:
                changes[key] += 1
                pose = GROUP_START[key]
            for role, match in zip(ROLES, (left, right)):
                if match:
                    result.append((role, pose, *(s.upper() for s in match.groups())))
    if changes != Counter(dict.fromkeys(GROUP_START, 1)):
        raise ValueError("ambiguous printed group boundaries")
    return result


def fields(row):
    # The published appendix uses “slown swim” and leaves the no-sucking and
    # not-scored milk cells empty; the main table prints 0 and a dash.
    return (row[5], row[4].replace("SLOWN", "SLOW"), row[6], row[8],
            row[9] or "0", row[10] or "-")


def paired_table(path, named):
    main=Counter(main_native(path))
    if main!=Counter(main_printed(path)) or sum(main.values())!=127:
        raise ValueError("two main Table 2 extractions disagree")
    supp=Counter(map(fields,named))
    agree=sum((main & supp).values())
    def ignore_depth(bank):
        return Counter((w[0],w[1],*w[3:]) for w in bank.elements())
    reduced=sum((ignore_depth(main) & ignore_depth(supp)).values())
    print(f"Table 2 vs Table S1: {agree}/127 exact, {reduced}/127 without depth zone.")
    print("Only main table:",dict(main-supp),"; only supplement:",dict(supp-main))
    if (agree, reduced) != (126, 127):
        raise ValueError("the published table correspondence was not reproduced")
    # Identify six records by role, posture, zone and nursing duration only.
    # Sucking duration and milk visibility are withheld from the lookup.
    targets = [
        (r, fields(r)) for r in named
        if (r[:3] == ("2019", "04 05", "LANA")
            or (r[:2] == ("2018", "05 02") and "TAUTOU AND ALI" in r[2]))
    ]
    if len(targets) != 6:
        raise ValueError("unexpected number of focal records")
    for row, expected in targets:
        choices = [item for item in main.elements() if item[:4] == expected[:4]]
        if choices != [expected]:
            raise ValueError(f"nonunique link without using outcomes: {row[:4]}")
    early = [r for r in named if r[2:4] == ("LANA", "MYSTÈRE")]
    if len(early) != 1 or fields(early[0])[3:] != ("125", "0", "-"):
        raise ValueError("the early caregiver film no longer has the expected outcome")
    print("Earlier 08:54 Lana/Mystère film: 125 s nursing posture, zero active sucking observed.")
    if sum(not r[9] and not r[10] for r in named) != 40:
        raise ValueError("appendix blank counts changed")
    if sum(item[4:] == ("0", "-") for item in main.elements()) != 40:
        raise ValueError("main-table observed zeros changed")
    print("Six unique links without outcome matching; 40 paired blanks in S1, "
          "40 zero-sucking/not-scored milk entries in Table 2.")
    print("2018-05-02 Miss Tautou and Ali: unnamed main-table match observed sucking=0, milk not scored.")



def audit(path):
    rows = two_parses(path)
    paired_table(path, rows)
    focal = sorted((r for r in rows if r[:3]==("2019","04 05","LANA")),key=lambda r:minutes(r[7]))
    if len(focal) != 5:
        raise ValueError("unexpected number of Lana records on 5 April")
    print("Both parsers agree:",len(rows),"filmed records; Lana on 5 April:",len(focal))
    for r in focal:
        if r[3]=="GERMINE":
            t=minutes(r[7])
            print(f"Lana with Germine: {t//60:02}:{t%60:02}; {r[4].lower()}; "
                  f"{r[8]}s nursing, {r[9]}s active sucking, visible milk={r[10]}")
    offset_counterexample(focal)
    for overlap in (False,True):
        for margin in range(3):
            off,c = shifts(focal,margin,overlap)
            print("overlap" if overlap else "start",f"±{margin}min",f"{min(off):+d}..{max(off):+d}:",
                  f"09:58 unique with posture {c['vertical_0958_only']}/{len(off)};",
                  f"10:10 also compatible by time in {c['1010_time_only']}/{len(off)}")
    a,b=shifts(focal,0,True)
    if a != list(range(-15, 3)) or b != {"vertical_0958_only": 18, "1010_time_only": 15}:
        raise ValueError("clock sensitivity result was not reproduced")
    mixed=[r for r in rows if " AND " in r[2] or "," in r[2]]
    third=[r for r in mixed if "TAUTOU" in r[2]]
    if len(mixed) != 6 or len(third) != 2:
        raise ValueError("unexpected number of joint records")
    for r in third:
        other = next(x for x in re.split(r", | AND ",r[2]) if "TAUTOU" not in x)
        print(f"Miss Tautou as co-nursing calf: {r[0]}-{r[1].replace(' ','-')} with {other.title()} "
              f"at {r[3].title()}, {r[8]}s; sucking field in S1={r[9] or 'blank'}, milk field in S1={r[10] or 'blank'}.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("nursing_pdf",type=Path)
    audit(p.parse_args().nursing_pdf)
