"""T02, #349. Refit #242 after changing the recording window."""
import sys
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import next_click_mark as model

# Suspected release times in file seconds, from dive.py. Use only this
# recorder's flag. No corresponding sw090a flag is available there.
FLAGS = {"sw106a": 30655, "sw114b": 23390, "sw119a": 33470,
         "sw061b": 26830, "sw078a": 35600, "sw085a": 34260}


def retain(case, margin):
    flag = FLAGS.get(case.b.clock)
    return flag is None or case.b.t[case.k - 1] < (flag - margin) * 10**9


def score(label, predictions):
    groups = model.group(predictions, lambda p: p.f.date)
    losses = [fmean(fmean(p.error(rule) for p in rows) for rows in groups.values())
              for rule in ("base", "pace", "revpace", "phase")]
    print(label, len(predictions), sum(p.f.y for p in predictions),
          *(f"{v:.12f}" for v in losses), flush=True)
    return losses[0] - losses[1]


def main(root):
    # The parent reader verifies all its inputs. Only S01 enters the fits.
    rows = [r for r in model.inputs(root) if r.clock in model.DEV]
    cases = list(model.collect(rows))
    if (len(cases), sum(c.y for c in cases)) != (296, 141):
        raise ValueError("Unexpected parent decisions")
    model.emit("No flag:", *sorted(set(model.DEV) - FLAGS.keys()))
    for c in cases:
        if not retain(c, 30):
            model.emit("Excluded", c.b.rec, "B", c.b.line, "k", c.k, "A", c.a.line,
                       "seconds", c.b.t[c.k - 1] / 1e9, "continued", c.y,
                       "pace", c.pace, "also excluded at zero", not retain(c, 0))
    print("scenario n yes history pace reverse phase")
    original = list(model.folds(cases))
    score("original", original)
    # Post hoc explanation of the weight change on the flagged date.
    for p in original:
        if p.f.date == "20140416":
            model.emit("April 16", p.f.b.line, "k", p.f.k, "A", p.f.a.line, "y", p.f.y,
                       "base", f"{p.base:.9f}", "pace", f"{p.probability('pace'):.9f}",
                       "gain", f"{p.error('base') - p.error('pace'):.9f}")
    score("fixed", [p for p in original if retain(p.f, 30)])
    screened = [c for c in cases if retain(c, 30)]
    fitted = list(model.folds(screened))
    score("refit", fitted)
    score("zero", list(model.folds([c for c in cases if retain(c, 0)])))
    dates = model.group(fitted, lambda p: p.f.date)
    for day in sorted(dates):
        score("day:" + day, dates[day])

    # First decisions and all covariates are fixed within REC. Deletion
    # precedes standardization, fitting and scoring on each remaining fold.
    for rec in sorted({c.b.rec for c in screened}):
        subset = [c for c in screened if c.b.rec != rec]
        gain = score("omit:" + rec, list(model.folds(subset)))
        missing = dates.keys() - {c.date for c in subset}
        if missing:
            model.emit("Omission drops a date", rec, *sorted(missing))
        elif gain <= 0:
            model.emit("Nonpositive gain without", rec, f"{gain:.9f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
