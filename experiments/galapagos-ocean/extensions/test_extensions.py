"""Offline release checks. No optional scientific packages or network needed."""

import csv
import hashlib
import unittest
from collections import Counter
from datetime import date
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAC = HERE / "pacific"
DOM = HERE / "dominica"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def total(rows, key):
    return sum(int(r[key]) for r in rows)


def subset(rows, **kwargs):
    return [r for r in rows if all(r[k] == v for k, v in kwargs.items())]


class Release(unittest.TestCase):
    def test_hashes_and_public_fields(self):
        for folder in (PAC, DOM):
            entries = (folder / "outputs.sha256").read_text().splitlines()
            self.assertEqual(len(entries), 7)
            self.assertEqual(
                {s.split()[1] for s in entries}, {p.name for p in folder.glob("*.csv")}
            )
            for entry in entries:
                sha, name = entry.split()
                path = folder / name
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), sha)
                rows = read(path)
                self.assertTrue(all(None not in r and None not in r.values() for r in rows))
                self.assertFalse(
                    set(k.lower() for k in rows[0])
                    & {"latitude", "longitude", "urn", "ais", "idn", "name", "rec", "tsto", "ici1"}
                )
        for manifest, expected in [("inputs.sha256", 791), ("tags.sha256", 23)]:
            entries = (HERE / manifest).read_text().splitlines()
            self.assertEqual(len(entries), expected)
            self.assertEqual(len({entry.split()[1] for entry in entries}), expected)
            for entry in entries:
                sha, name = entry.split()
                self.assertRegex(sha, "^[0-9a-f]{64}$")
                self.assertFalse(Path(name).is_absolute() or ".." in Path(name).parts)


class Pacific(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = read(PAC / "galapagos.csv")
        cls.p = read(PAC / "pacific.csv")
        cls.rows = cls.g + cls.p
        cls.samples = read(PAC / "samples.csv")

    def test_parent_values_and_counts(self):
        for before, after in [
            ("daily.csv", subset(self.g, cohort="original")),
            ("optics.csv", subset(read(PAC / "optics.csv"), region="GAL")),
        ]:
            old = read(HERE.parent / "context" / before)
            index = {r["date"]: r for r in after}
            self.assertEqual(len(old), len(index) if before == "daily.csv" else 38)
            for r in old:
                self.assertEqual({k: index[r["date"]][k] for k in r}, r)
        original = {r["date"]: r for r in read(HERE.parent / "data" / "codas.csv")}
        for r in subset(self.samples, cohort="original"):
            q = original[r["date"]]
            self.assertEqual((q["clan"], q["n"]), (r["clan"], r["codas"]))
            for k in tuple(f"n{i}" for i in range(2, 10)) + ("n10plus",):
                self.assertEqual(q[k], r[k])
            self.assertEqual(
                sum(int(v) for k, v in q.items() if k.startswith("unique")),
                int(r["distinct_vectors"]),
            )
        self.assertEqual(
            (total(self.g, "primary"), total(subset(self.g, primary="1"), "codas")), (75, 7927)
        )

    def test_new_galapagos_days(self):
        new = subset(self.g, cohort="unassigned")
        self.assertEqual((len(new), total(new, "codas"), total(new, "photo_match")), (18, 306, 13))
        self.assertTrue(all(not r["clan"] and not int(r["primary"]) for r in new))
        self.assertEqual(sum(bool(r["unit_labels"]) for r in new), 8)
        self.assertEqual(
            (len(self.g), total(self.g, "codas"), total(self.g, "photo_match")), (122, 10958, 88)
        )
        (early,) = subset(self.g, cohort="pre_sst")
        self.assertEqual((early["date"], early["codas"]), ("1978-02-28", "54"))
        self.assertTrue(early["air_c"] and early["moon_cycle"])
        self.assertFalse(early["sst_c"] or early["mon_theta_5m_c"] or early["chl_mgm3"])

    def test_archive_keys(self):
        s = {(r["region"], r["date"]): r for r in self.samples}
        self.assertEqual(
            (len(s), len(self.samples), len(self.rows), total(self.rows, "codas")),
            (256, 256, 256, 24237 - 36 - 1),
        )
        self.assertEqual(len({r["region"] for r in self.p}), 22)
        known = [r for r in self.p if r["clan"]]
        self.assertEqual(
            (len(known), total(known, "codas"), total(self.p, "codas")), (92, 12866, 13242)
        )
        for r in self.rows:
            q = s.pop((r["region"], r["date"]))
            for k in ("codas", "cohort", "clan"):
                self.assertEqual(r[k], q[k])
            self.assertEqual(
                sum(int(v) for k, v in q.items() if k.startswith("n")), int(q["codas"])
            )
            self.assertLessEqual(int(q["distinct_vectors"]), int(q["codas"]))
        self.assertEqual(sum(int(r["codas"]) - int(r["positioned_codas"]) for r in self.samples), 3)

    def test_ocean_support(self):
        optics = read(PAC / "optics.csv")
        self.assertEqual(len(optics), 143)
        self.assertEqual(
            {(q["region"], q["date"]) for q in optics},
            {(r["region"], r["date"]) for r in self.rows if r["chl_status"] != "pre_sensor"},
        )
        for r in self.rows:
            self.assertEqual(r["chl_status"] == "usable", bool(r["chl_mgm3"]))
            self.assertEqual(int(r["chl_prior7_days"] or 0) >= 2, bool(r["chl_prior7_mgm3"]))
            if r["local_level_limit_m"]:
                self.assertLess(float(r["local_level_limit_m"]), float(r["bottom_m"]))
            if r["sst_c"]:
                self.assertTrue(-3 < float(r["sst_c"]) < 40 and 0 <= float(r["sst_error_c"]) < 5)
            self.assertTrue(0 <= float(r["moon_lit_frac"]) <= 1)
        for k, n in [
            ("anom_prior3_c", 255),
            ("wind_ms", 256),
            ("bottom_m", 254),
            ("mon_theta_949m_c", 235),
            ("chl_mgm3", 64),
            ("chl_prior7_mgm3", 122),
        ]:
            self.assertEqual(sum(bool(r[k]) for r in self.rows), n)
        c = read(PAC / "coverage.csv")
        self.assertEqual(
            (len(c), total(c, "dates"), total(c, "codas"), total(c, "depth_supported_949m")),
            (100, 256, 24200, 219),
        )

    def test_unit_pairs(self):
        days = {r["date"]: set(r["unit_labels"].split("|")) for r in self.g if r["unit_labels"]}
        u = read(PAC / "unit_pairs.csv")
        self.assertEqual((len(days), len(u), total(u, "original_pair")), (36, 173, 97))
        expected = {
            (a, b): bool(days[a] & days[b])
            for a, b in combinations(sorted(days), 2)
            if a[:4] == b[:4]
        }
        self.assertEqual(
            {(r["date_a"], r["date_b"]): bool(int(r["shared_unit"])) for r in u}, expected
        )
        other = subset(u, year="1989", shared_unit="0")
        self.assertEqual(len(other), 6)
        self.assertTrue(all(not r["same_clan"] and r["both_20"] == "1" for r in other))
        old = read(HERE.parent / "context" / "social_pairs.csv")
        self.assertEqual(
            {(r["date_a"], r["date_b"], r["shared_unit"]) for r in u if int(r["original_pair"])},
            {(r["date_a"], r["date_b"], r["shared_unit"]) for r in old if int(r["both_unit"])},
        )

    def test_japan_extrapolation(self):
        gal = read(HERE.parent / "data" / "pairs.csv")
        japan = read(PAC / "japan_pairs.csv")
        for r in gal + japan:
            gap = date.fromisoformat(r["date_b"]) - date.fromisoformat(r["date_a"])
            self.assertEqual(gap.days, int(r["days"]))

        earlier = [r for r in gal if int(r["year"]) < 2007]
        self.assertEqual((len(gal), len(earlier)), (338, 274))
        for group in (gal, earlier):
            self.assertTrue(all(float(r["km"]) >= 0 for r in group))
            zero_days = [int(r["days"]) for r in group if float(r["km"]) == 0]
            self.assertEqual(zero_days, [31])

        self.assertEqual(len(japan), 25)
        self.assertTrue(all(r["same_reported_position"] == "1" for r in japan))
        gaps = [int(r["days"]) for r in japan]
        self.assertEqual((min(gaps), max(gaps)), (1, 27))

    def test_screen(self):
        def key(r):
            return r["region"], r["date"][:4], r["clan"]

        def enough(r):
            return bool(r["clan"] and r["anom_prior3_c"] and int(r["codas"]) >= 20)

        counts = Counter(key(r) for r in self.rows if enough(r))
        for r in self.rows:
            self.assertEqual(int(r["screened"]), enough(r) and counts[key(r)] >= 5)
        japan = subset(self.p, screened="1")
        self.assertEqual(
            Counter(map(key, japan)), {("JPN_Ku", "2007", "RI"): 6, ("JPN_Og", "2008", "SH"): 5}
        )
        self.assertEqual(total(japan, "codas"), 978)
        pairs = read(PAC / "japan_pairs.csv")
        self.assertEqual(len(pairs), 25)
        self.assertEqual(
            {
                (r["region"], r["date_a"], r["date_b"])
                for r in pairs
                if r["same_reported_position"] == "1"
            },
            {
                (x["region"], x["date"], y["date"])
                for x, y in combinations(japan, 2)
                if key(x) == key(y)
            },
        )


class Dominica(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = read(DOM / "dialogue_context.csv")
        cls.m = read(DOM / "dialogue_motion.csv")
        cls.t = read(DOM / "retag_context.csv")
        cls.tags = read(DOM / "deployments.csv")
        cls.recs = read(DOM / "recordings.csv")

    def test_alignment(self):
        for rs, n in ((self.s, 3840), (self.m, 3840), (self.t, 3933)):
            self.assertEqual([int(r["row"]) for r in rs], list(range(2, n + 2)))
        self.assertEqual(len(set(r["ship_row"] for r in self.t)), 3933)
        matches = [r for r in self.s if r["ship_row"]]
        self.assertEqual(len(matches), 1083)
        self.assertEqual(len(set(r["ship_row"] for r in matches)), 1083)
        self.assertEqual(sum(bool(r["retag_row"]) for r in matches), 1077)
        for r in self.s:
            if r["retag_row"]:
                t = self.t[int(r["retag_row"]) - 2]
                self.assertEqual(
                    (r["ship_row"], r["tag"], r["retag_risk"]),
                    (t["ship_row"], t["tag"], t["dual_credit"]),
                )
            self.assertLessEqual(int(r["last5_other"]), int(r["last5_marks"]))
            if r["next_role"] in ("tie", "edge"):
                self.assertFalse(r["next_gap_s"])
            if int(r["single_click"]):
                self.assertFalse(r["view_risk"] or r["dual_credit"])
        self.assertEqual((total(self.s, "single_click"), total(self.s, "duration_flag")), (8, 1))
        self.assertEqual(len(subset(self.s, dual_credit="1")), 109)

    def test_exposure_denominators(self):
        self.assertEqual(
            (len(self.tags), len(self.recs), len(set(r["date"] for r in self.recs))), (23, 219, 13)
        )
        for rs in (self.tags, self.recs):
            for k, n in [
                ("marks", 3840),
                ("focal", 1394),
                ("no_label", 2757),
                ("noise_1", 374),
                ("noise_0", 709),
                ("ais_1", 184),
                ("ais_0", 397),
                ("motion_ok", 3729),
                ("noise_motion", 1058),
            ]:
                self.assertEqual(total(rs, k), n)
            for r in rs:
                self.assertEqual(
                    int(r["marks"]), sum(int(r[k]) for k in ("noise_0", "noise_1", "no_label"))
                )
                self.assertLessEqual(int(r["ais_1"]) + int(r["ais_0"]), int(r["noise_0"]))
        for rs, n, d in ((self.tags, 12, 8), (self.recs, 8, 5)):
            mixed = [r for r in rs if int(r["noise_0"]) and int(r["noise_1"])]
            self.assertEqual((len(mixed), len(set(r["date"] for r in mixed))), (n, d))
        self.assertEqual(total(self.tags, "s19_noise_1") + total(self.tags, "s19_noise_0"), 1392)
        self.assertEqual(len(subset(self.t, tag="sw103a")), 134)

    def test_sensor_masks_and_dive_reference(self):
        self.assertEqual(
            Counter(r["motion"] for r in self.m), {"ok": 3729, "release": 59, "clock": 52}
        )
        self.assertEqual(Counter(r["motion"] for r in self.t), {"ok": 3874, "release": 59})
        for events, measurements in ((self.s, self.m), (self.t, self.t)):
            for event, m in zip(events, measurements, strict=True):
                if m["motion"] != "ok":
                    self.assertEqual(
                        event["tag"], {"clock": "sw133a", "release": "sw106a"}[m["motion"]]
                    )
                for k in (
                    "depth_m",
                    "pitch_deg",
                    "vertical_ms",
                    "accel_norm_sd",
                    "heading_change_deg",
                    "roll_abs_deg",
                ):
                    self.assertEqual(bool(m[k]), m["motion"] == "ok")
        # Independent check against the repository's existing W02 derivation.
        reference = read(HERE.parents[1] / "dive-events.csv")
        self.assertEqual(len(reference), 45)
        for r in reference:
            i = int(r["dialogue_row"]) - 2
            self.assertEqual(r["tag"], self.s[i]["tag"])
            self.assertEqual(int(r["descending"]), float(self.m[i]["vertical_ms"]) >= 0.9)

    def test_history(self):
        h = read(DOM / "historical_recordings.csv")
        units = read(DOM / "unit_days.csv")
        self.assertEqual((len(h), len(units), len({r["date"] for r in h})), (435, 109, 97))
        self.assertEqual(
            (total(h, "marks"), total(units, "codas"), total(h, "vector_conflicts")),
            (8719, 8719, 29),
        )
        self.assertEqual((total(h, "dialogue_matches"), total(h, "retag_matches")), (1049, 3745))
        self.assertEqual(total(h, "noise_1") + total(h, "noise_0"), 1334)
        counts = Counter()
        for r in h:
            counts[r["date"], r["unit"]] += int(r["marks"])
        self.assertEqual(counts, {(r["date"], r["unit"]): int(r["codas"]) for r in units})


if __name__ == "__main__":
    unittest.main()
