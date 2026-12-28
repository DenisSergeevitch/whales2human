"""Independent CSV joins and QR check of letter-gap/plan.md on the same recordings."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pandas as pd


def read(name, key="codanum"):
    path = Path(sys.argv[1]) / name
    pins = {Path(p).name: digest for digest, p in
            map(str.split, Path("experiments/vowel.sha256").read_text().splitlines())}
    pins["time.csv"] = pins["dswp-2014-2016-retagged-maor-2025.csv"]
    pins["galapagos.csv"] = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
    if sha256(path.read_bytes()).hexdigest() != pins[name]:
        raise ValueError(name)
    frame = pd.read_csv(path, dtype=str, na_filter=False)
    return frame.set_index(frame[key].astype(int), verify_integrity=True).sort_index()


def eligible(frame):
    letters = frame.autovpkcodastr
    assert letters.str.fullmatch("[ai]*").all()
    gaps = frame[["ICI1", "ICI2", "ICI3", "ICI4"]].apply(pd.to_numeric, errors="coerce")
    valid = np.isfinite(gaps) & gaps.ge(.015)
    use = letters.str.len().ge(3) & valid.iloc[:, :3].all(axis=1)
    result = np.log(gaps.loc[use, ["ICI1", "ICI2", "ICI3"]])
    result["switch"] = letters.str[1].ne(letters.str[2]).loc[use]
    result["fifth"] = valid.ICI4.loc[use]
    result["date"] = frame.date.loc[use]
    changed = result[result.switch]
    print("rows dates switches switch_dates", len(result), result.date.nunique(),
          len(changed), changed.date.nunique())
    assert len(changed) >= 20 and changed.date.nunique() >= 5
    return result


def design(data):
    x, y = data.ICI1, data.ICI2
    return np.column_stack([np.ones(len(x)), x, y, x*x, x*y, y*y, data.switch])


def samples():
    labels = read("codasp.csv")[["autovpkcodastr", "focal"]]
    metadata = read("codamd.csv").focal.rename("other")
    times = read("time.csv", "codaNUM2018")
    times["date"] = times.Date.str[-4:] + "-" + times.Tag.str[2:5]
    joined = times.join(metadata, how="inner").join(labels, how="inner")
    flag = joined.focal.map({"True": 1, "False": 0})
    train = eligible(joined[joined.other.eq(joined.focal) & joined.Focal.astype(float).eq(flag)])
    test = eligible(read("galapagos.csv"))
    return train, test


def check(train, test):
    assert len(train) >= 25 and test.date.nunique() >= 10

    # Sorted numeric training keys resolve ties through a stable sort.
    assert train.index.is_monotonic_increasing
    a, b = design(train), design(test)
    target = train.ICI3.to_numpy()
    predictions = pd.DataFrame({"last": test.ICI2})
    predictions["nearest"] = [
        np.median(target[np.argsort(((a[:, 1:3] - point)**2).sum(axis=1), kind="stable")[:25]])
        for point in b[:, 1:3]]
    for size, name in [(6, "quadratic"), (7, "augmented")]:
        q, r = np.linalg.qr(a[:, :size])
        predictions[name] = b[:, :size] @ np.linalg.solve(r, q.T @ target)
    errors = predictions.sub(test.ICI3, axis=0).abs()
    days = errors.groupby(test.date, sort=True).mean()
    fifth = errors[test.fifth].groupby(test.date).mean()
    print("date means", *errors.columns)
    print("primary", len(test), len(days), *(f"{v:.9f}" for v in days.mean()))
    print("fifth", test.fifth.sum(), len(fifth), *(f"{v:.9f}" for v in fifth.mean()))
    draws = np.random.default_rng(3570).integers(0, len(days), size=(10000, len(days)))
    print("rival relative_gain difference low high min_drop_day fifth_difference passes")
    for rival in ("last", "nearest", "quadratic"):
        delta = days[rival] - days.augmented
        gain = delta.mean() / days[rival].mean()
        low, high = np.quantile(delta.to_numpy()[draws].mean(axis=1), [.025, .975])
        worst = (delta.sum() - delta.max()) / (len(days) - 1)
        extra = (fifth[rival] - fifth.augmented).mean()
        values = gain, delta.mean(), low, high, worst, extra
        print(rival, *(f"{v:.9f}" for v in values), gain >= .02 and min(low, worst, extra) > 0)


if __name__ == "__main__":
    check(*samples())
