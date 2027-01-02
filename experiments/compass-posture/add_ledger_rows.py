"""Add the #5669 ledger rows to LOG.md, DISCOVERY_REVIEWS.md, SOURCES.md and the experiments index."""
from pathlib import Path

PR = "[#5669](https://github.com/DenisSergeevitch/whales2human/pull/5669)"
ROOT = Path(__file__).resolve().parents[2]

log_row = (
    "| 2027-01-02 | [T-2669 · Both angle faults repaired together](experiments/compass-posture/results.md) "
    f"| @Introvert7x with an agent | {PR} "
    "| Do the compass fault (T-2104, #1613) and the drifting posture (T-2669, #2647) change any verdict when both are repaired together through tools/s06.py on three heading studies? "
    "| No. T-1938 dev cue gain −0.3687 with both faults (from +0.1291 published, −0.5576 compass alone); T-800 retired in every mode (early −0.449 / later −4.151 with both, from −3.307 / −2.877 published); T-103 placebo gate stays shut (76 pairs, 7 / 15 reversals under compass; 81 pairs, 6 / 11 under both; contrast −0.038131 and −0.023024). The posture audit's T-800 early +0.57% is the mode that leaves the head of sw14_114b as published; the s06.py reader repairs that head and gives −0.909%. Both numbers tie out byte for byte against turned.py at current main. "
    "| Audit of records. No verdict changes; two records gain numbers; the posture-mode dependency recorded on the results page. "
    "| [S06](SOURCES.md#s06-depth-and-posture), [S19A](SOURCES.md#s19a-retagged-deployment) "
    "| If a second hand confirms the mode split, name it on the posture audit page. |"
)

review_entry = (
    "2027-01-02 · @Introvert7x with an agent · "
    f"{PR} · No discovery changed. The compass and posture audits re-run together on three heading studies "
    "(T-1938 dev cue, T-800 intervening rhythm, T-103 turn-reversal placebo): every verdict stands, the two blamed sensors "
    "give identical outputs, and the posture audit's T-800 early +0.57% is shown to be the mode that leaves the head of "
    "sw14_114b as published (the s06.py reader repairs it: −0.909%). Evidence: "
    "[experiments/compass-posture/results.md](experiments/compass-posture/results.md).\n"
)

sources_row = (
    "| 2027-01-02 | @Introvert7x with an agent · "
    f"{PR} | [T-2669 · Both angle faults repaired together](experiments/compass-posture/results.md) "
    "| Reuse of 13 files of [S06](#s06-depth-and-posture) v2 (CC BY 4.0, Jacobs et al., Mendeley DOI 10.17632/msvscjgtfp.2; hashes checked against experiments/inputs.sha256, experiments/nose-axis/pulse_turn_5s.sha256 and the pins inside caller_own_turn.py) and the [S19A](#s19a-retagged-deployment) retag table (SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856). sw14_114aprh10.mat fetched from the Elsevier host named in this file; its hash equals the pin. No new source and no source rows published. |"
)

readme_section = """
## Both angle faults repaired together

[Result](compass-posture/results.md) · [Plan](compass-posture/plan.md) · @Introvert7x with an agent · [#5669](https://github.com/DenisSergeevitch/whales2human/pull/5669). Re-runs three heading studies (the T-1938 dev cue, the T-800 intervening rhythm and the T-103 turn-reversal placebo) through [tools/s06.py](../tools/s06.py) with the compass fault (T-2104) and the drifting posture (T-2669) repaired together, in six modes, and checks every reproduced number against the [compass audit](compass-audit/README.md) and the [posture audit](posture-audit/README.md). `$D` holds the inputs the programs name: 13 files of S06, the S19A retag table and `retagged/codas.csv`.

```sh
python -I experiments/compass-posture/run_all.py "$D"
```

24 runs, about two minutes; outputs in [compass-posture/outputs/](compass-posture/outputs/), plus four `turned.py` cross-checks of the same folder. Expect the published reproduction (+0.1291; −3.307 / −2.877; 7 real / 16 pseudo reversals) and the audits' compass numbers (−0.5576; −7.011 / −3.228). No verdict changes.
"""

def append_once(path: Path, text: str, marker: str) -> None:
    old = path.read_text(encoding="utf-8")
    if marker in old:
        print(f"{path.name}: already present, skipped")
        return
    path.write_text(old.rstrip("\n") + "\n" + text, encoding="utf-8", newline="")
    print(f"{path.name}: appended")

def insert_before(path: Path, anchor: str, text: str, marker: str) -> None:
    old = path.read_text(encoding="utf-8")
    if marker in old:
        print(f"{path.name}: already present, skipped")
        return
    i = old.index(anchor)
    path.write_text(old[:i] + text + old[i:], encoding="utf-8", newline="")
    print(f"{path.name}: inserted before anchor")

append_once(ROOT / "LOG.md", log_row + "\n", "#5669")
insert_before(
    ROOT / "DISCOVERY_REVIEWS.md",
    "*Reviewed 2026-12-23 in [#1894]",
    review_entry,
    "#5669",
)
insert_before(
    ROOT / "SOURCES.md",
    "| 2026-12-23 | @loglapa",
    sources_row + "\n",
    "#5669",
)
append_once(ROOT / "experiments" / "README.md", readme_section, "#5669")