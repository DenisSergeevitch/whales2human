"""Usage: python3 -I experiments/catch_up_forecast_compare.py

Added after review: compares the scored run and the independent recount, as recorded verbatim in
catch-up-forecast-checks.md, value by value under the same key (comparison, risk set, date or summary), not as
unordered numbers. Standard library only; reads only the checks file next to this script.
"""

import re
from pathlib import Path

TEXT = Path(__file__).with_name("catch-up-forecast-checks.md").read_text()


def block(title):
    """The first ```text block after a heading line equal to `title`."""
    after = TEXT.split(f"\n{title}\n", 1)[1]
    return after.split("```text\n", 1)[1].split("\n```", 1)[0].splitlines()


def scorer(lines):
    out, cur = {}, None
    for line in lines:
        m = re.match(r"== (K|W) over (B|W), (tag|same-cluster) risk sets: pooled (-?[\d.]+) nats/start "
                     r"\(date bootstrap (-?[\d.]+) to (-?[\d.]+)\); positive on (\d+) of 14 scored dates; "
                     r"without 2015-03-02 (-?[\d.]+)", line)
        if m:
            cur = (f"{m[1]}/{m[2]}", m[3])
            for key, value in zip(("pooled", "boot_lo", "boot_hi", "positive", "without 2015-03-02"), m.groups()[3:]):
                out[cur + (key,)] = float(value)
            continue
        m = re.match(r"\s+(\d{4}-\d\d-\d\d): starts \d+, gain (-?[\d.]+)", line)
        if m and cur:
            out[cur + (m[1],)] = float(m[2])
            continue
        m = re.match(r"\s+(S19A|S04) starts only: pooled (-?[\d.]+)", line)
        if m and cur:
            out[(cur[0], "tag", m[1])] = float(m[2])  # the frozen by-cohort rows use tag risk sets
            continue
        m = re.match(r"\s+K over (B|W): fit (\S+), score \S+ (-?[\d.]+); fit (\S+), score \S+ (-?[\d.]+)", line)
        if m:
            out[(f"K/{m[1]}", "transfer", f"fit {m[2]}")] = float(m[3])
            out[(f"K/{m[1]}", "transfer", f"fit {m[4]}")] = float(m[5])
    return out


def recount(lines):
    out, comp = {}, None
    for line in lines:
        if re.fullmatch(r"(K|W) vs (B|W)", line.strip()):
            comp = line.strip().replace(" vs ", "/")
            continue
        m = re.match(r"\s+(Pooled|S19A|S04|\d{4}-\d\d-\d\d): tag=([+-][\d.]+); same-cluster=([+-][\d.]+)", line)
        if m:
            key = "pooled" if m[1] == "Pooled" else m[1]
            out[(comp, "tag", key)], out[(comp, "same-cluster", key)] = float(m[2]), float(m[3])
            continue
        m = re.match(r"\s+(tag|same-cluster) bootstrap 95% interval: \[([+-][\d.]+), ([+-][\d.]+)\]", line)
        if m:
            out[(comp, m[1], "boot_lo")], out[(comp, m[1], "boot_hi")] = float(m[2]), float(m[3])
            continue
        m = re.match(r"\s+Tag positive dates: (\d+)/14; without 2015-03-02: ([+-][\d.]+)", line)
        if m:
            out[(comp, "tag", "positive")], out[(comp, "tag", "without 2015-03-02")] = float(m[1]), float(m[2])
            continue
        m = re.match(r"Transfer (\S+) -> \S+: K vs B=([+-][\d.]+); K vs W=([+-][\d.]+)", line)
        if m:
            out[("K/B", "transfer", f"fit {m[1]}")], out[("K/W", "transfer", f"fit {m[1]}")] = float(m[2]), float(m[3])
    return out


def main():
    s, c = scorer(block("### Scored run (verbatim)")), recount(block("### Recount (verbatim)"))
    shared = sorted(set(s) & set(c))
    bad = [(k, s[k], c[k]) for k in shared if abs(s[k] - c[k]) > 5e-7]
    gains = [k for k in shared if k[2] == "pooled" or re.match(r"\d{4}-", k[2])]
    print(f"keyed values in both outputs {len(shared)}, differing by more than 5e-7: {len(bad)}")
    print(f"  pooled and per-date gains (3 comparisons x 2 risk sets): {len(gains)}")
    for name, test in (("bootstrap bounds", lambda k: k[2].startswith("boot")),
                       ("by-cohort gains, tag risk sets", lambda k: k[2] in ("S19A", "S04")),
                       ("transfers", lambda k: k[1] == "transfer"),
                       ("positive-date counts", lambda k: k[2] == "positive"),
                       ("gains without 2015-03-02", lambda k: k[2] == "without 2015-03-02")):
        print(f"  {name}: {sum(map(test, shared))}")
    for k, a, b in bad:
        print("  DIFFERENT", k, a, b)
    only_s, only_c = sorted(set(s) - set(c)), sorted(set(c) - set(s))
    print(f"scorer only {len(only_s)}: " + "; ".join(" ".join(k) for k in only_s))
    print(f"recount only {len(only_c)}: " + "; ".join(" ".join(k) for k in only_c))


if __name__ == "__main__":
    main()
