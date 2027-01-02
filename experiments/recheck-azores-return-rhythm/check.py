"""Independent replay with a scalar event scan and exhaustive distances."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
import json
from math import ceil, isfinite, isnan
import os
from pathlib import Path
from statistics import mean
from xml.etree import ElementTree
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.spatial.distance import cdist

Q = 10_000_000


def workbook_rows(path):
    with ZipFile(path) as workbook:
        book = ElementTree.fromstring(workbook.read("xl/workbook.xml"))
        sheet = next(node for node in book.findall(".//{*}sheet") if node.get("name") == "allcodas")
        relationship = next(value for key, value in sheet.attrib.items() if key.endswith("}id"))
        links = ElementTree.fromstring(workbook.read("xl/_rels/workbook.xml.rels"))
        file = next(link.get("Target") for link in links if link.get("Id") == relationship)
        file = file.lstrip("/") if file.startswith("/") else f"xl/{file}"
        strings = ["".join(node.itertext()) for node in ElementTree.fromstring(workbook.read("xl/sharedStrings.xml"))]
        xml = ElementTree.iterparse(workbook.open(file), events=("end",))
        records = (node for _, node in xml if node.tag.endswith("}row"))
        titles = {}
        for row_number, record in enumerate(records):
            if row_number > 4930:
                break
            cells = {}
            for cell in record:
                value = cell.find("{*}v")
                if value is None:
                    continue
                col = cell.get("r").rstrip("0123456789")
                cells[col] = strings[int(value.text)] if cell.get("t") == "s" else value.text
            record.clear()
            if row_number == 0:
                titles = {value: col for col, value in cells.items()}
                continue
            unit = cells[titles["Unit"]]
            if unit in {"K", "P"}:
                continue
            n = int(cells[titles["nClicks"]])
            if n < 5:
                continue
            text = [cells.get(titles[f"ICI{i}"]) for i in range(1, n)]
            if any(value is None or not isfinite(float(value)) or float(value) <= 0 for value in text):
                continue
            yield ([float(value) for value in text[:4]], cells[titles["ELKI2name"]].split()[-1].upper() == "1+1+3",
                   unit, int(float(cells[titles["Date"]])))


def classifier(path):
    gaps, labelled, units, dates = (np.array(column) for column in zip(*workbook_rows(path)))
    label_dates, sizes = np.unique(dates, return_counts=True)
    keep = sum(sorted(sizes.tolist())[-2:]) + 7
    distance = cdist(gaps, gaps, metric="sqeuclidean")
    order = np.argsort(distance, axis=1, kind="stable")[:, :keep].copy()
    distances = np.take_along_axis(distance, order, axis=1)
    del distance

    def prediction(query_order, query_distance, allowed):
        allowed_columns = allowed[query_order]
        kept = np.cumsum(allowed_columns, axis=1)
        rows, cols = np.nonzero(allowed_columns & (kept <= 7))
        if len(cols) != len(query_order) * 7:
            raise ValueError("Reference scan cannot find seven neighbours")
        nearest = query_order[rows, cols].reshape(-1, 7)
        selected = labelled[nearest].all(axis=1) & (units[nearest] != units[nearest[:, :1]]).any(axis=1)
        return selected, query_distance[rows, cols].reshape(-1, 7)[:, 6]

    def historical(outer, true_only):
        positives = []
        votes = np.zeros(len(labelled), dtype=bool)
        seventh = np.zeros(len(labelled))
        for date in label_dates:
            if outer == date:
                continue
            query = dates == date
            if true_only:
                query &= labelled
            allowed = (dates != date) & (dates != outer)
            pick, radius = prediction(order[query], distances[query], allowed)
            votes[query], seventh[query] = pick, radius
            hits = pick & labelled[query]
            if hits.any():
                positives.append(radius[hits])
        if len(positives) < 10:
            raise ValueError("Reference support below ten dates")
        candidates = sorted(np.concatenate(positives))
        return votes, seventh, candidates[ceil(.95 * len(candidates)) - 1]

    vote, rank_distance, cutoff = historical(None, False)
    marks = np.zeros(len(vote), dtype=bool)
    for day in label_dates:
        _, _, inner_cutoff = historical(day, True)
        rows = dates == day
        marks[rows] = vote[rows] & (rank_distance[rows] <= inner_cutoff)
    ref = [int((marks & labelled).sum()), int(labelled.sum()), int((marks & ~labelled).sum()), int((~labelled).sum())]
    if ref != [1207, 1490, 16, 2094]:
        raise ValueError(f"Published historical comparison differs: {ref}")

    def classify(batch):
        results = []
        for start in range(0, len(batch), 256):
            a = cdist(np.asarray(batch[start:start + 256]) / Q, gaps, metric="sqeuclidean")
            i = np.argsort(a, axis=1, kind="stable")[:, :7]
            result = labelled[i].all(axis=1) & (units[i] != units[i[:, :1]]).any(axis=1)
            result &= a[np.arange(len(i)), i[:, 6]] <= cutoff
            results.extend(result.astype(int).tolist())
        return results

    return classify, ref, 1000 * float(np.sqrt(cutoff))


def finite(vector):
    return [float(value) for value in vector.reshape(-1) if isfinite(value)]


def native(root):
    arrays = {}
    for suffix, field in (("data", "whale"), ("echo", "echo"), ("dive", "diving")):
        arrays[field] = loadmat(root / f"sw17_196a_{suffix}.mat", struct_as_record=False)[field].ravel()
    if any(len(value) != 27 for value in arrays.values()):
        raise ValueError("Wrong encounter length")
    return zip(arrays["whale"], arrays["echo"], arrays["diving"], strict=True)


def intervals(values):
    return [y - x for x, y in zip(values[:-1], values[1:], strict=True)]


def gap_ok(values):
    return min(values) >= Q // 50 and max(values) <= 2 * Q


def matched(root, path):
    count = Counter()
    all_groups = defaultdict(list)
    excluded_dives = []
    for number, (whale, echo, dive) in enumerate(native(root), 1):
        for source in (whale, echo):
            if int(source.dive_no.item()) != number:
                raise ValueError("Dive order mismatch")
        if (str(np.asarray(dive.name.item()).item()) != "sw17_196a" or dive.depth_fs.item() != 25
                or whale.dive_oldno.tolist() != echo.dive_oldno.tolist()):
            raise ValueError("Tag linkage fails")
        opening, closing = dive.dive_start.item(), dive.dive_end.item()
        if dive.depth_data.size != dive.pitch_data.size or abs(
            dive.depth_data.size - round((closing - opening) * 25) - 1
        ) > 1:
            excluded_dives.append(number)
            continue
        click = finite(whale.CLclean)
        if click != finite(echo.CLclean) or any(a >= b for a, b in zip(click, click[1:])):
            raise ValueError("Conflicting direct mark copies")
        official = set(finite(whale.CLreg))
        if np.isinf(whale.buzz_start).any() or np.isinf(whale.buzz_end).any():
            raise ValueError("Infinite buzz bounds")
        buzz = list(zip(finite(whale.buzz_start), finite(whale.buzz_end), strict=True))
        if any(a > b for a, b in buzz):
            raise ValueError("Reversed buzz")
        field = getattr(echo, path)
        if field.dtype.kind != "O":
            if field.size and not all(isnan(value) for value in field.ravel()):
                raise ValueError("Nonempty noncell echo field")
            count["no_path_dive"] += 1
            continue
        credited = defaultdict(dict)
        for ix, cell in enumerate(field.flatten(order="F"), 1):
            if not cell.size or all(isnan(value) for value in cell.ravel()):
                continue
            if cell.ndim != 2 or cell.shape[1] != 3:
                raise ValueError("Wrong echo cell shape")
            for iy, (t, d, _) in enumerate(cell.tolist(), 1):
                count["knots"] += 1
                if not (isfinite(t) and isfinite(d) and d > 0):
                    count["invalid_knot"] += 1
                    continue
                j = bisect_left(click, t)
                ixes = []
                k = j - 1
                while k >= 0 and abs(click[k] - t) <= 0.001:
                    ixes.append(k)
                    k -= 1
                k = j
                while k < len(click) and abs(click[k] - t) <= 0.001:
                    ixes.append(k)
                    k += 1
                if len(ixes) != 1:
                    count["unlinked_knot"] += 1
                elif (t, d) in credited[ixes[0]]:
                    count["identical_knot"] += 1
                else:
                    credited[ixes[0]][t, d] = (ix, iy)
        windows = defaultdict(list)
        for i, origins in credited.items():
            if len(origins) > 1:
                count["conflicting_credit"] += len(origins)
                continue
            ((t, delay), (track, knot)), = origins.items()
            r = t + delay
            right = bisect_right(click, r)
            left = right - 3
            if left < 0 or left + 4 >= len(click) or not click[right - 1] < r < click[right]:
                count["bracket"] += 1
                continue
            points = click[left:left + 5]
            if not all(opening + 30 <= x < closing - 30 for x in (click[i], r, *points)):
                count["trim"] += 1
            elif not official.issuperset(points) or any(a <= points[4] and b >= points[0] for a, b in buzz):
                count["nonregular_or_buzz"] += 1
            else:
                given = [round(x * Q) for x in points]
                windows[left].append((track, knot, given, round(r * Q)))
        for left, options in sorted(windows.items()):
            if len(options) > 1:
                count["conflicting_bracket"] += len(options)
                continue
            track, knot, given, arrival = options[0]
            if not gap_ok(intervals(given)) or not gap_ok(intervals(given[:3] + [arrival, given[3]])):
                count["gap_screen"] += 1
                continue
            count["real_eligible"] += 1
            all_groups[number, (given[3] - given[2]) // (Q // 10)].append((left, track, knot, given, arrival))
    rows = []
    for (number, _), members in all_groups.items():
        if len(members) < 2:
            count["singleton_phase"] += 1
            continue
        for idx, (left, track, knot, p, r) in enumerate(members):
            donor, _, _, s, v = members[(idx + 1) % len(members)]
            numerator, denominator = v - s[2], s[3] - s[2]
            product = numerator * (p[3] - p[2])
            whole, remainder = divmod(product, denominator)
            moved = p[2] + whole + (2 * remainder > denominator or 2 * remainder == denominator and whole % 2)
            if not gap_ok(intervals(p[:3] + [moved, p[3]])):
                count["decoy_gap_screen"] += 1
                continue
            count["shared"] += 1
            count["equal_phase"] += product == denominator * (r - p[2])
            rows.append((number, left + 1, track, knot, p, r, moved, donor + 1))
    return sorted(rows), count, excluded_dives


def summarize(cases, ordinal):
    bins = defaultdict(Counter)
    patterns = Counter()
    for locators, *scores in cases:
        values = scores[ordinal]
        clean, real, decoy = values[:3]
        key = bins[locators[0]]
        key.update(n=1, clean=clean, real=real, decoy=decoy, negative=int(not clean),
                   new_real=int(not clean and real), new_decoy=int(not clean and decoy))
        patterns["".join(map(str, values[:3]))] += 1
        for shift_label, marks in zip(("early", "late"), (values[3:5], values[5:7]), strict=True):
            if None in marks:
                key[f"{shift_label}_excluded"] += 1
            elif not clean:
                key.update({f"{shift_label}_negative": 1, f"{shift_label}_new_real": marks[0],
                            f"{shift_label}_new_decoy": marks[1]})
    totals = {key: sum(counts[key] for counts in bins.values()) for key in {k for val in bins.values() for k in val}}
    contrasts = {d: (c["new_real"] - c["new_decoy"]) / c["negative"] for d, c in bins.items() if c["negative"]}
    support = totals.get("negative", 0) >= 100 and len(contrasts) >= 3
    deleted = {d: mean(value for other, value in contrasts.items() if d != other) for d in contrasts} if len(
        contrasts
    ) >= 2 else {}
    average = mean(contrasts.values()) if contrasts else None
    return {"total": totals, "dives": bins, "patterns": patterns, "equal_dive": average, "leave_dive_out": deleted,
            "supported": support, "phase_advantage": average > 0 and min(deleted.values()) > 0 if support else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        with (args.inputs / name).open("rb") as file:
            if file_digest(file, "sha256").hexdigest() != digest:
                raise ValueError(f"Input digest mismatch for {name}")
    strict, ref, guard = classifier(args.inputs / "Results.xlsx")
    output = {"reference": ref, "guard_ms": guard}
    for path in ("surface", "bottom"):
        rows, count, excluded = matched(args.inputs, path)
        by_case = []
        for dive, left, track, knot, p, r, x, donor in rows:
            views = [intervals(p)]
            for arrival in (r, x, r - Q // 1000, x - Q // 1000, r + Q // 1000, x + Q // 1000):
                candidate = intervals(p[:3] + [arrival, p[3]])
                views.append(candidate if gap_ok(candidate) else None)
            by_case.append(([dive, left, track, knot, donor], views))
        votes = iter(strict([view for _, views in by_case for view in views if view is not None]))
        digest = sha256()
        cases = []
        separable = []
        last = defaultdict(int)
        for locators, views in by_case:
            labels = [next(votes) if view is not None else None for view in views]
            broad = []
            for view in views:
                if view is None:
                    broad.append(None)
                else:
                    a, b, c, d = view
                    broad.append(int(a > c and a > d and b > c and b > d and 5 * (a + b) >= 7 * (c + d)))
            case = [locators, labels, broad]
            cases.append(case)
            dive, left, *_ = locators
            if left > last[dive]:
                separable.append(case)
                last[dive] = left + 4
            digest.update(json.dumps(case, separators=(",", ":")).encode())
        result = {"coverage": count, "digest": digest.hexdigest()}
        for k, name in enumerate(("strict", "broad")):
            result[name] = summarize(cases, k)
            result[name]["disjoint"] = summarize(separable, k)["dives"]
        output[path] = result
        if excluded != [27]:
            raise ValueError(f"Unexpected sensor exclusions: {excluded}")
    if args.compare:
        expected = json.loads(args.compare.read_text(encoding="utf-8-sig"))
        found = json.loads(json.dumps(output))
        if expected != found:
            keys = [key for key in expected if expected[key] != found.get(key)]
            raise ValueError(f"Main and independent replays differ at {keys}")
    print(json.dumps(output, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
