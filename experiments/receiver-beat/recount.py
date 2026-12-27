"""Quick check of the negative result from the rounded public date rows. Standard library."""
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean


def recount():
    lines = (Path(__file__).with_name("result.txt")).read_text(encoding="utf-8").splitlines()
    # Restrict to the evaluation table, before the removal of shared Blake dates.
    header = lines.index("subset n C y Cy H H+C gain")
    end = next(i for i,s in enumerate(lines) if s.startswith("no_shared_Blake"))
    weekly = {}
    daily = {}
    grouped = defaultdict(list)
    for s in lines[header+1:end]:
        key, *data = s.split()
        if key.startswith("week_"):
            weekly[key[5:]] = data
        elif key.isdigit():
            day = datetime.strptime(key, "%Y%m%d")
            monday = datetime.fromordinal(day.toordinal() - day.weekday())
            grouped[monday.strftime("%Y%m%d")].append(data)
            daily[key] = data
    if set(weekly) != set(grouped):
        raise ValueError("Missing week")

    def combine(rows):
        totals = [sum(int(r[i]) for r in rows) for i in range(4)]
        averages = [sum(int(r[0])*float(r[i]) for r in rows)/totals[0] for i in range(4,7)]
        return totals, averages

    for key, rows in grouped.items():
        totals, scores = combine(rows)
        if totals != list(map(int,weekly[key][:4])) or any(
                abs(x-float(y)) > 1.1e-8 for x,y in zip(scores,weekly[key][4:])):
            raise ValueError("Week mismatch " + key)
    (n,c,y,cy),(h,added,gain) = combine(daily.values())
    print(n, "decisions on", len(daily), "dates in", len(weekly), "weeks")
    print(f"on time with cue {cy}/{c}, without cue {y-cy}/{n-c}")
    print(f"H {h:.7f} H+C {added:.7f} gain {gain:+.7f}")
    print(f"equal dates {mean(float(r[-1]) for r in daily.values()):+.7f}")
    ordered = sorted(daily, key=lambda k: (-int(daily[k][0]), k))
    for k in (1,2):
        totals, scores = combine([daily[d] for d in ordered[k:]])
        print("omit", *ordered[:k], "remaining", totals[0], f"gain {scores[-1]:+.7f}")
    print("below +0.001" if gain < .001 else "check other guards")


if __name__ == "__main__":
    recount()
