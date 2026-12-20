"""Pressure-defined review index and whole-prefix coverage on one recorder at a time."""
from datetime import date, timedelta
from fractions import Fraction

from forecast import SEC as S, sensor_name


def schedule(rows, step, after):
    cuts = []
    for r in rows:
        if after == 120 and not r["wide"]:
            continue
        t = r["sample"] * step
        a, b = t-90*S, t+after*S
        if cuts and a <= cuts[-1][1]:
            cuts[-1][1] = max(cuts[-1][1], b)
        else:
            cuts.append([a, b])
    return cuts


def clock(t):
    cs = round(100 * t / S)
    return f"{cs//360000:02d}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"


def recording_date(tag):
    year = 2000 + int(sensor_name(tag)[2:4])
    return date(year, 1, 1) + timedelta(days=int(tag[:3])-1)


def append_windows(windows, tag, cuts, stop):
    name = sensor_name(tag)
    day = recording_date(tag)
    for a, b in cuts:
        windows.append(dict(window_id=f"R{len(windows)+1:03d}", recording_date=day, tag=tag,
                            sensor_file=name, start_seconds=a/S, end_seconds_exclusive=b/S,
                            start_hhmmss=clock(a), end_hhmmss=clock(b), duration_seconds=(b-a)/S,
                            check_tail=int(b > stop)))


def audit_tag(calls, cuts, limit, bracket):
    left, right = 0, limit
    if bracket:
        left = max(left, min(c.times[0] for c in calls))
        right = min(right, max(c.times[-1] for c in calls)+1)
    if left >= right:
        raise ValueError("Empty tag time range")
    ranges = [(max(a, left), min(b, right)) for a, b in cuts if b > left and a < right]
    length = sum(b-a for a, b in ranges)
    starts = [(c.times[0], c.times[4]) for c in calls if len(c.times) >= 5
              and c.times[0] >= left and c.times[4] < right]
    full = sum(any(a <= u and v < b for a, b in ranges) for u, v in starts)
    fifth = sum(any(a <= v < b for a, b in ranges) for _, v in starts)
    clips = sum(any(a <= u and v < b for u, v in starts) for a, b in ranges)
    # Uniform circular translation of all the cuts on this tag. A prefix must fit whole.
    shifted = sum(max(0, (b-a)-(v-u)) for u, v in starts for a, b in ranges)
    return dict(time_s=(right-left)/S, review_s=length/S, segments=len(ranges),
                segments_with_prefix=clips, available=len(starts), fifth=fifth, full=full,
                expected=float(Fraction(shifted, right-left)),
                expected_fifth=float(Fraction(length*len(starts), right-left)))


def summary(rows):
    total = {k: sum(r[k] for r in rows) for k in rows[0] if k != "tag"}
    got, ref = total["full"], total["expected"]
    total["over_expected"] = sum(r["full"] > r["expected"] for r in rows)
    total["under_expected"] = sum(r["full"] < r["expected"] for r in rows)
    total["gain_factor"] = got/ref
    total["time_percent"] = 100*total["review_s"]/total["time_s"]
    total["kept_percent"] = 100*got/total["available"]
    leave_one_out = [(got-r["full"])/(ref-r["expected"]) for r in rows]
    total["drop_one_ratio"] = [min(leave_one_out), max(leave_one_out)]
    return total
