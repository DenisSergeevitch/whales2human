"""Fixed input pins and study definitions from plan.md."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S06_READER = "0a6fc0e2dd61b680d58764960fd4912506855804"
DEPLOYMENTS = "ae798904cb481f66eba65af4ebf4f6c482e9cdde"
PAIRS = (
    ("2014-04-16", "sw14_106a", "sw14_106b", 12898.0, 2.0),
    ("2014-04-24", "sw14_114a", "sw14_114b", 4286.0, 2.0),
    ("2015-04-10", "sw15_100a", "sw15_100b", 2751.0, 5.0),
)
WEAR = {
    "sw14_106a": (9925, 30598),
    "sw14_106b": (0, 32117),
    "sw14_114a": (3050, 27988),
    "sw14_114b": (0, 23339),
    "sw15_100a": (0, 20510),
    "sw15_100b": (0, 33917),
}
DIGESTS = {
    "sw14_106a": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "sw14_106b": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114a": "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
    "sw14_114b": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "sw15_100a": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "sw15_100b": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
}
FLAGS = frozenset((
    106, 110, 156, 161, 166, 169, 175, 176, 182, 269, 293, 396, 465,
    550, 552, 555, 558, 644, 779, 781, 859, 860, 883, 892, 896, 1013,
    1038, 1072, 1194, 1198, 1206, 1237, 1238, 1340, 1347, 1376,
    1379, 1391, 1432, 1458, 1473, 1637, 1644, 1645, 1650, 1657,
    1695, 1699, 1753, 1802, 1843, 1882, 1883, 2197, 2238, 2254,
    2420, 2452, 2459, 2555, 2571, 2605, 2708, 2773, 2774, 2838,
    2860, 3137, 3165, 3228, 3313, 3367, 3368, 3415, 3462, 3641,
))
csv_tag = {f"sw{tag[5:]}": tag for tag in WEAR}
GATES = ("listed", "unmasked", "no_conflict", "mapped", "window", "deep", "gap")
METRICS = ("both_continue", "caller_recorded", "other_recorded", "observed",
           "caller_share", "other_share", "before")


def prepare_imports():
    """Allow direct isolated runs to find the adjacent study and S06 reader."""
    sys.path.insert(0, str(ROOT / "tools"))
