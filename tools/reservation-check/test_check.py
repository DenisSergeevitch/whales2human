"""Offline regression checks. Inputs below are synthetic or published metadata."""
from datetime import date, timedelta
import hashlib
import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import runpy
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
app = runpy.run_path(str(HERE / "check.py"))
RAW = (HERE / "registry.json").read_text(encoding="utf-8")
INDEX = app["registry"](RAW)
HEADER = "source,recorder,recording,start_s,end_s,pad_s\n"


def review(rows, index=INDEX, held=None):
    return app["scan"](io.StringIO(HEADER + rows), index, held)


class PublicHolds(unittest.TestCase):
    def test_published_collision(self):
        # #4384 comment 8138487932. Reconstruct only the two proposed
        # +/-10 s windows. The proposal rows contain no measured values.
        for row in [
            "SADEON,BLE2018-384,20181129T114618Z,440.6,460.6,0",
            "ADEON,AMAR384,AMAR384.20191016T004618Z.flac,215.3,235.3,0",
        ]:
            self.assertIn("4223", review(row))
            # The earlier #1545 list alone would miss both. Neither file
            # belongs to its held set (dev, shared respectively).
            self.assertEqual(["4223"], review(row, held=set()))

    def test_archive_aliases(self):
        for key in ["S01", "S19A", "S06", "S82R", "S58B", "S429C", "S07", "S1821W", "S3858N", "S566C"]:
            self.assertEqual(["4413"], review(f"{key},,,,,0"))
        self.assertEqual(["4480-first", "4480-second"], review("SRHGOM,,,,,0"))

    def test_tables_without_recorder(self):
        for key in ["whale-minutes", "T-2986", "LOUDER-SEA", "T-4105", "start-stop",
                    "T-2069", "S-AEONS", "experiments/whale-minutes/",
                    "experiments/louder-sea", "experiments/start-stop/"]:
            self.assertEqual(["1545", "1863", "4223"], review(f"{key},,,,,0"), key)
        for key in ["turn-to-starter", "T-3944", "experiments/turn-to-starter/"]:
            self.assertEqual(["1545", "4223"], review(f"{key},,,,,0"), key)

    def test_table_device_and_date_filters(self):
        self.assertEqual(["4223"], review("whale-minutes,BLE2018-508,,,,0"))
        self.assertEqual(["1863"], review("start-stop,2022,20220210T235950Z,1,2,0"))
        self.assertEqual([], review("start-stop,2022,20220209T235950Z,1,2,0"))
        self.assertEqual(["4223"], review(
            "T-3944,AMAR384,20181129T114618Z,440.6,460.6,0", held=set()))
        for row in ["T-3944,AMAR511,,,,0", "whale-minutes,unknown,,,,0",
                    "experiments/start-stop/../,,,1,2,0"]:
            with self.assertRaises((ValueError, KeyError)):
                review(row)

    def test_view_registry(self):
        data = json.loads(RAW)
        del data["views"]
        self.assertEqual(["1545", "4223"], review("SADEON,,,,,0", app["registry"](json.dumps(data))))
        for bad in [RAW.replace('"T-2986"', '"ADEON"'),
                    RAW.replace('"T-4105"', '"T-2069"'),
                    RAW.replace('["SADEON", "S-AEON"]', '[]'),
                    RAW.replace('["SADEON", "S-AEON"]', '["SADEON", "UNKNOWN"]')]:
            with self.assertRaises(ValueError):
                app["registry"](bad)

    def test_reported_release_needs_verification(self):
        data = json.loads(RAW)
        hold = next(h for h in data["holds"] if h["id"] == "4413")
        self.assertTrue(hold["reported_release"].endswith("/4413#issuecomment-8156335378"))
        self.assertEqual(["4413"], review("S06,,,,,0"))
        hold["release"] = hold.pop("reported_release")
        self.assertEqual([], review("S06,,,,,0", app["registry"](json.dumps(data))))
        with self.assertRaises(ValueError):
            app["registry"](RAW.replace("/4413#issuecomment-", "/4480#issuecomment-"))

    def test_recorder_scope(self):
        self.assertEqual(["4223"], review("SADEON,ble2018-508,,,,0"))
        self.assertEqual(["1545"], review("SADEON,AMAR509,,,,0"))
        self.assertEqual(["1545", "4223"], review("SADEON,,,,,0"))

    def test_aeon_days_and_padding(self):
        def row(day, pad):
            return f"AEON,2022,{day}T235950Z,1,10,{pad}"
        self.assertEqual([], review(row("20220209", "0")))
        self.assertEqual(["1863"], review(row("20220209", "0.000001")))
        self.assertEqual(["1863"], review(row("20220210", "0")))
        self.assertEqual(["1863"], review("AEON,AMAR511,20220209T235950Z,,,0"))
        self.assertEqual(["1863"], review("AEON,AMAR511,20220428T000000Z,1,2,2"))

    def test_1863_calendar_projection(self):
        # SHA-256 of sorted ISO dates with part held or spent, LF separators.
        days = next(r["days"] for r in INDEX[2] if r["id"] == "1863")
        dates = []
        for lo, hi in days:
            day = date.fromisoformat(lo)
            while day <= date.fromisoformat(hi):
                dates.append(day.isoformat())
                day += timedelta(days=1)
        self.assertEqual(len(dates), 545 + 148)
        self.assertEqual(hashlib.sha256("\n".join(dates).encode()).hexdigest(),
                         "094988bda212a929dd212573849c7267b0b97c8e24ddb2a5a49106ae6680169d")

    def test_exact_intervals(self):
        data = json.loads(RAW)
        hold = next(h for h in data["holds"] if h["id"] == "4223")
        hold.update(recorders=["AMAR508"], file="20200101T010000Z",
                    window_s=["5.1", "9"])
        data["holds"] = [hold]
        idx = app["registry"](json.dumps(data))
        prefix = "SADEON,AMAR508,20200101T010000Z,"
        self.assertEqual([], review(prefix + "0,5.1,0", idx))
        self.assertEqual([], review(prefix + "9,10,0", idx))
        self.assertEqual(["4223"], review(prefix + "9,10,0.01", idx))
        self.assertEqual(["4223"], review(prefix + "1,8,0", idx))
        self.assertEqual(["4223"], review(prefix + ",,0", idx))
        self.assertEqual([], review(prefix.replace("010000", "020000") + "6,8,0", idx))

    def test_no_expiry_and_separate_releases(self):
        j = json.loads(RAW)
        first = next(h for h in j["holds"] if h["id"] == "4480-first")
        first["earliest_utc"] = "2001-01-01T00:00:00Z"
        self.assertEqual(2, len(review("SRHGOM,,,,,0", app["registry"](json.dumps(j)))))
        # Fictional release URL. First count can never release second count.
        first["release"] = "https://github.com/DenisSergeevitch/whales2human/pull/4480#issuecomment-1"
        self.assertEqual(["4480-second"], review("SRHGOM,,,,,0", app["registry"](json.dumps(j))))

    def test_reject_bad_config(self):
        for bad in [
            RAW.replace('"AMAR508"', '"AMAR384"', 1),
            RAW.replace('"days"', '"dates"'),
            RAW.replace('2022-02-10', '20220210'),
            RAW.replace('null', '"done"'),
            RAW.replace('"4480-second"', '"4480-first"'),
        ]:
            with self.assertRaises((ValueError, KeyError)):
                app["registry"](bad)

    def test_malformed_input_stops_whole_batch(self):
        for row in [
            "", "S01,,,4,4,0", "S01,,,0,1,-1", "S01,,,0,1,0.0000001",
            "S01,,,nan,1,0", "ADEON,AMAR384,AMAR705.20181129T114618Z,1,3,0",
            "ADEON,AMAR384,20181199T114618Z,,,0", "AEON,AMAR705,,,,0",
            "SSS,,,,,0", "SADEON,AMAR384,,1,2,0", "S06,,,,0", "S01,,,,,0,extra",
            "S06,,,,,0\nunknown,,,,,0",
        ]:
            with self.assertRaises((ValueError, KeyError), msg=row):
                review(row)

    def test_cli_and_privacy(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "private.csv"
            for row, expected in [
                ("SRHGOM,,opaque-id,,,0", 1),
                ("AEON,AMAR511,20220110T000000Z,5,8,0", 0),
                ("SRHGOM,,opaque-id,3,1,0", 2),
            ]:
                path.write_text(HEADER + row, encoding="utf-8")
                output = io.StringIO()
                with redirect_stdout(output), redirect_stderr(output):
                    self.assertEqual(expected, app["main"]([str(path)]))
                self.assertNotIn("opaque-id", output.getvalue())
                self.assertNotIn(str(path), output.getvalue())

    def test_t1545_projection(self):
        # Full replay when installed in the repository.
        path = HERE.parents[1] / "experiments/adeon-coupling-files.csv"
        if not path.is_file():
            self.skipTest("T-1545 sibling manifest unavailable in standalone copy")
        keys = app["held_files"](path)
        self.assertEqual(549, len(keys))
        self.assertEqual(["4223"], review(
            "SADEON,AMAR384,20181129T114618Z,440.6,460.6,0\n"
            "SADEON,AMAR384,20191016T004618Z,215.3,235.3,0", held=keys))
        self.assertEqual(["1545", "4223"], review(
            "SADEON,AMAR384,20181115T010618Z,1,2,0", held=keys))


if __name__ == "__main__":
    unittest.main()
