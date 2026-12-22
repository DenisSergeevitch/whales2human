# <module_header>
#   <purpose>Replays frozen T02 scoring after four predeclared post-selection role-attribution censorship masks</purpose>
#   <classifiers>
#     <domain>whale-communication</domain>
#     <layer>experiment</layer>
#     <tech>python-stdlib</tech>
#   </classifiers>
#   <invariants>
#     <inv id="INV-ROLE-03" req="REQ-ROLE-003" exp="EXP-ROLE-003" checks="unchanged public selection and report consumers run sequentially for all four frozen masks with the direct cue required exactly once and the original seven sorted dates retained" proof="log:sensitivity" />
#   </invariants>
#   <modulemap>
#     <symbol name="variant_removed">Applies one frozen mask predicate to an issued row</symbol>
#     <symbol name="row_label">Formats an issued row locator for removal accounting</symbol>
#     <symbol name="main">Selects once, prints each mask and delegates every variant to the public report</symbol>
#   </modulemap>
#   <grep_summary>next role sensitivity, disputed role labels, cue 2285, sw090a005_32985, 2014-04-29, sequential public report</grep_summary>
#   <structure>▶ public select → ○ variant∋mask → ⚡ removal accounting+sequential public report → ⎋ complete output</structure>
#   <changes>simplified to a sequential compact public replay without reparsing or parallel workers</changes>
# </module_header>
"""Compact public replay of the frozen T02 role-label sensitivity masks."""
import runpy
import sys
from pathlib import Path

DISPUTED_CUE = 2285
DISPUTED_TARGET = 2286
DISPUTED_REC = "sw090a005_32985"
DISPUTED_DATE = "2014-04-29"
VARIANTS = (
    ("a_cue_2285_target_2286", "remove only cue 2285 targeting 2286"),
    ("b_rec_sw090a005_32985", "remove the entire recording sw090a005_32985"),
    ("c_date_2014_04_29", "remove all 2014-04-29 opportunities"),
    ("d_b_union_c", "remove both sw090a005_32985 and all 2014-04-29 opportunities"),
)


def variant_removed(row, name):
    direct = row["cue"] == DISPUTED_CUE and row["target"] == DISPUTED_TARGET
    recording = row["rec"] == DISPUTED_REC
    day = row["date"] == DISPUTED_DATE
    if name == "a_cue_2285_target_2286":
        return direct
    if name == "b_rec_sw090a005_32985":
        return recording
    if name == "c_date_2014_04_29":
        return day
    if name == "d_b_union_c":
        return recording or day
    raise ValueError(f"unknown variant {name}")


def row_label(row):
    target = "-" if row["target"] is None else row["target"]
    outcome = "-" if row["y"] is None else row["y"]
    return f"{row['cue']}->{target}:{row['reason']}:y{outcome}"


def main():
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: python3 -I {Path(__file__).as_posix()} CSV")
    here = Path(__file__).resolve().parent
    selector = runpy.run_path(str(here / "next_role.py"))
    scorer = runpy.run_path(str(here / "next_role_score.py"))
    rows = selector["select"](sys.argv[1])
    dates = sorted(selector["DATE_DEPLOYMENTS"])
    print("T02 sensitivity to disputed role labels; frozen plan experiments/next-role-sensitivity-plan.md at 75e6ab2")
    print(f"Public selection issued {len(rows)} rows; sorted original dates: {', '.join(dates)}")
    print("Masks are applied only to issued rows before fitting; labels and suppressed windows stay unchanged.")
    for name, label in VARIANTS:
        removed = [row for row in rows if variant_removed(row, name)]
        kept = [row for row in rows if not variant_removed(row, name)]
        if name == "a_cue_2285_target_2286" and (len(removed) != 1 or removed[0]["target"] != DISPUTED_TARGET):
            raise SystemExit("frozen cue 2285 targeting 2286 was not found exactly once in the issued rows")
        scored = sum(row["reason"] == "scored" for row in removed)
        locators = ",".join(row_label(row) for row in removed) or "-"
        print(f"\nVARIANT {name}: {label}")
        print(f"removed {len(removed)} issued rows ({scored} scored, {len(removed) - scored} censored); "
              f"kept {len(kept)}; rows {locators}")
        scorer["report"](kept, dates)


if __name__ == "__main__":
    main()
