"""Run the frozen channel-blind study and print aggregate results only."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

from artificial import examples
from assignment import COMBINED, screen
from directions import SETTINGS, evaluate
from fits import causal, two_locations
from independent import verify, measurements
from pipeline import BUOYS, DECOYS, SPECS, load_navigation, reconstruct, stream, track
from s09_3of4_pace import KeepAliveConn

ROOT = Path(__file__).resolve().parent
WORK = Path(tempfile.gettempdir()) / "channel-blind-work"


def label(status):
    if status is None:
        return "abstain"
    if status == "open":
        return "unresolved"
    if status == "order":
        return "order_excluded"
    if status == "inconsistent":
        return "inconsistent"
    if status.startswith("direction-"):
        return "excluded"
    raise ValueError(status)


def verdict_labels(result):
    return {"x_to_y": label(result[0]), "y_to_x": label(result[1])}


def fit_json(fit):
    if fit is None:
        return None
    a, t, b, u = fit
    return {"x": {"position_mm": list(a), "emission_time_us": t},
            "y": {"position_mm": list(b), "emission_time_us": u}}


def navigation_check(folder):
    expected = {}
    for line in (ROOT / "navigation.sha256").read_text().splitlines():
        if line and not line.startswith("#"):
            digest, name = line.split()
            expected[name] = digest
    for _, filename, _, _ in SPECS:
        name = filename + ".acd.f64"
        blob = (Path(folder) / name).read_bytes()
        if sha256(blob).hexdigest() != expected[name]:
            raise ValueError(f"navigation_hash_{name}")


def summary(data, key):
    count = Counter()
    accepted = set()
    verdicts = {}
    for i, pair in enumerate(data):
        result, strict = evaluate(pair.stations, pair.motion, pair.arrivals, SETTINGS[key])
        verify(pair.stations, pair.motion, pair.arrivals, SETTINGS[key], (0, 1, 2), result, strict)
        possible = causal(pair.fit)
        if possible and key == "direct":
            for side in (0, 1):
                assert not possible[side] or result[side] == "open"
            assert "inconsistent" not in result
        count["pairs"] += 1
        count["fit"] += pair.fit is not None
        count["strict"] += strict
        count["strict_fit"] += strict and pair.fit is not None
        count["causal_examples"] += bool(possible and any(possible)) if key == "direct" else 0
        for side, name in enumerate(("forward", "reverse")):
            count[name + "_" + result[side].split("-")[0]] += 1
        if strict and result[0].startswith("direction-") and pair.fit is not None:
            accepted.add(i)
        verdicts[i] = verdict_labels(result)
    print(key, dict(sorted(count.items())), "fitted strict directional exclusions", len(accepted))
    return accepted, verdicts


def prepare(data_folder):
    navigation_check(data_folder)
    WORK.mkdir(exist_ok=True)
    audio_path = WORK / "audio.json"
    audio = json.loads(audio_path.read_text()) if audio_path.exists() else {}
    conn = KeepAliveConn()
    real, decoys = [], []
    track_manifest = {"schema_version": 1, "tracks": []}
    try:
        for spec in SPECS:
            date, filename, start, duration = spec
            tag = f"{date}_{start}_{duration}"
            env = WORK / f"{tag}.npz"
            if not env.exists():
                print("stream", tag, file=sys.stderr, flush=True)
                _, hashes = stream(conn, spec, env)
                audio[filename] = hashes
                audio_path.write_text(json.dumps(audio, indent=2, sort_keys=True))
            pos = load_navigation(data_folder, spec)
            ref, emitted, stats = track(env, spec, pos)
            # Post-result denominator diagnostic: no selection rule or score changes.
            gaps = []
            for _, local_id, rows in emitted:
                times = [round(row[0] * 1_000_000) for row in rows]
                gaps.extend(b - a for a, b in zip(times, times[1:]))
                track_manifest["tracks"].append({
                    "id": len(track_manifest["tracks"]), "date": date, "ref": ref,
                    "local_track_id": local_id, "reference_times_us": times})
            print("track_coverage", date, "clicks", sum(len(rows) for _, _, rows in emitted),
                  "minimum_adjacent_gap_ms", min(gaps) / 1000 if gaps else None,
                  "adjacent_pairs_le_40000us", sum(g <= 40000 for g in gaps))
            pairs = reconstruct(spec, emitted, pos)
            print("real", date, "ref", ref, dict(stats), "candidate_pairs", len(pairs))
            real.extend(pairs)
            for name, shifts in DECOYS.items():
                ref_d, emitted_d, stats_d = track(env, spec, pos, shifts)
                pairs_d = reconstruct(spec, emitted_d, pos)
                applicable = not (len(shifts) == 1 and ref_d in shifts)
                print("decoy", date, name, "ref", ref_d, dict(stats_d),
                      "candidate_pairs", len(pairs_d), "two_unshifted_applicable", applicable)
                decoys.append((date, name, pairs_d, applicable))
    finally:
        conn.close()
    Path("/tmp/channel-blind-tracks.json").write_text(json.dumps(track_manifest))
    return real, decoys, audio


def main(data_folder):
    examples()
    data, decoys, audio = prepare(data_folder)
    print("total real candidate pairs", len(data))
    for i, pair in enumerate(data):
        if i % 20 == 0:
            print("direct fit", i, "/", len(data), file=sys.stderr, flush=True)
        pair.fit = two_locations(pair)
    primary, primary_verdicts = summary(data, "direct")
    all_verdicts = {i: {"labels": {"primary": primary_verdicts[i]}} for i in range(len(data))}
    retained = primary.copy()
    for key in ("slow", "fast", "interval", "wide", "wide_joint", "surface", "single"):
        accepted, verdicts = summary(data, key)
        retained &= accepted
        output_key = {"interval": "joint", "surface": "direct_surface_7"}.get(key, key)
        for i, value in verdicts.items():
            all_verdicts[i]["labels"][output_key] = value
        print("  original primary retained", len(primary & accepted))
    print("primary exclusions retained by every direct sensitivity", len(retained))

    by_date = Counter(data[i].date for i in primary)
    strict_fit_dates = Counter(p.date for p in data if p.fit is not None and
                               evaluate(p.stations, p.motion, p.arrivals, SETTINGS["direct"])[1])
    eligible_dates = {d for d, n in strict_fit_dates.items() if n >= 10}
    coverage_n = sum(strict_fit_dates[d] for d in eligible_dates)
    print("strict fitted pairs by date", dict(sorted(strict_fit_dates.items())))
    print("primary exclusions by date", dict(sorted(by_date.items())),
          "coverage_dates", len(eligible_dates), "coverage_pairs", coverage_n)

    used, separated = set(), set()
    for i, pair in enumerate(data):
        keys = set(pair.lines)
        if not used & keys:
            used.update(keys)
            separated.add(i)
    print("non-reused rows pairs and primary exclusions", len(separated), len(primary & separated))
    for label_name, setting in (("surface", SETTINGS["surface"]), ("combined", COMBINED)):
        counts = Counter()
        fitted = set()
        for i, pair in enumerate(data):
            mode, n, result = screen(pair.stations, pair.motion, pair.arrivals, setting)
            counts["stations_" + str(n)] += 1
            counts[mode] += 1
            if mode != "open" and pair.fit is not None:
                fitted.add(i)
            if result is not None:
                all_verdicts[i].setdefault("forced", {})[label_name] = {
                    "mask": 7, **verdict_labels(result)}
        print(label_name, "forced associations", dict(sorted(counts.items())),
              "with direct fits", len(fitted), "primary retained", len(primary & fitted))

    decoy_candidates = 0
    for date, name, pairs, applicable in decoys:
        excluded = 0
        for pair in pairs:
            result, strict = evaluate(pair.stations, pair.motion, pair.arrivals, SETTINGS["direct"])
            excluded += strict and result[0].startswith("direction-")
        if applicable:
            decoy_candidates += len(pairs)
        print("decoy result", date, name, "candidates", len(pairs),
              "strict_directional", excluded, "counted_for_gate", applicable)
    print("decoy candidates for gate", decoy_candidates, "real", len(data),
          "rate", decoy_candidates / max(1, len(data)))

    candidates_json = {"schema_version": 1, "candidates": []}
    results_json = {"schema_version": 1, "verdicts": []}
    for i, pair in enumerate(data):
        candidates_json["candidates"].append({
            "id": i,
            "arrivals_us": [list(row) for row in pair.arrivals],
            "positions_mm": [[list(xyz) for xyz in pair.mm[:3]],
                             [list(xyz) for xyz in pair.mm[3:]]],
            "fit": fit_json(pair.fit),
        })
        results_json["verdicts"].append({"id": i, **all_verdicts[i]})
    Path("/tmp/channel-blind-candidates.json").write_text(json.dumps(candidates_json))
    Path("/tmp/channel-blind-results.json").write_text(json.dumps(results_json))

    guard_ok = len(eligible_dates) >= 2 and coverage_n >= 30 and decoy_candidates < 0.05 * len(data)
    if not guard_ok:
        verdict = "UNDERPOWERED"
    elif len(by_date) >= 2:
        verdict = "PASS"
    else:
        verdict = "FAIL"
    print("VERDICT", verdict)
    (ROOT / "audio.json").write_text(json.dumps(audio, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
