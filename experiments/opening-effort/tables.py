"""Create slim review tables. All simulation rows remain in the output directory."""
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from simulate import write


def rounded(row):
    return {k: round(v, 7) if isinstance(v, float) else v for k, v in row.items()}


def tables(root):
    decisions, reference, wide = [], [], []
    for r in (0, 1):
        for h in (1, 2, 4):
            def load(name):
                with (root/f"{name}-{r}-{h}.csv").open() as f:
                    return list(csv.DictReader(f))

            def pick(rows, **where):
                return next(x for x in rows if all(x[k] == str(v) for k, v in where.items()))

            source = load("verify")
            primary = next(x for x in source if x["law"] == "neutral" and
                           float(x["size_upper"]) <= .06 and float(x["exclude_lo"]) >= .80 and
                           float(pick(source, law="0.005", hours=x["hours"])["positive_lo"]) >= .80)
            cal = load("cal")
            target = pick(cal, **{"pass": True})
            budget = int(target["hours"])
            counts = {k: int(float(target[k])) for k in
                      ("groups10", "groups50", "groups90", "visits50", "pairs10", "pairs50", "pairs90",
                       "quick50", "mixed50")}
            scores = {k: float(target[k]) for k in
                      ("support", "null", "null_upper", "false_positive_all", "exclude", "exclude_lower",
                       "0.005_positive", "0.005_lower", "mixture_positive", "0.005_error", "mixture_error")}
            decisions.append(rounded(dict(regime=r, visit_h=h, first_verified_h=primary["hours"],
                                          calibrated_h=budget, attempts=budget//h,
                                          independent_planned=budget//(h*(1+r)), **counts, **scores)))
            for x in source:
                if x["hours"] != "192":
                    continue
                scores = {k: float(x[k]) for k in
                          ("delta", "quick_b_risk", "support", "above_zero", "below_zero", "reject_zero",
                           "conditional", "exclude_useful", "exceed_useful", "only_group_floor", "naive")}
                reference.append(rounded(dict(regime=r, visit_h=h, law=x["law"], **scores)))
            both = load("robust")
            if (r, h) == (1, 4):
                both.extend(load("extended"))
            for t in sorted({int(x["hours"]) for x in both}):
                rows = [x for x in both if int(x["hours"]) == t]
                assert len(rows) == 8
                def summary(kind, k, which):
                    return which(float(x[k]) for x in rows if x["law"] in kind)
                a, b = ("mid", "flat"), ("tilt", "mixture")
                wide.append(rounded(dict(regime=r, visit_h=h, hours=t, extension=t>576,
                                         all_pass=all(x["passes"] == "True" for x in rows),
                                         groups=rows[0]["groups"], visits=rows[0]["visits"],
                                         pairs=rows[0]["pairs"], worst_detect=summary(b, "success", min),
                                         worst_exclude=summary(a, "success", min),
                                         max_zero_error=summary(a, "error", max),
                                         max_target_error=summary(b, "error", max))))
    write(root/"design.csv", decisions)
    write(root/"reference.csv", reference)
    write(root/"robust-summary.csv", wide)


if __name__ == "__main__":
    tables(Path(sys.argv[1]))
