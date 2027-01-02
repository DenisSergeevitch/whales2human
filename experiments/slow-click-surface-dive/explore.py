"""Exploration on the development tags of 2016, 2017 and 2019 (S300F marks, S148M and S160W minute tables). Not a test.

python3 -I explore.py --data DIR_WITH_Rd_Rdata_AND_pages --out explore.txt"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "slow-click-hunt-over"))
import numpy as np
from plots import read                       # T-2258 reader of the S300F pages
from tables import s148m, s160w, shift       # T-2258 minute tables

sys.path.insert(0, HERE)
import importlib.util
spec = importlib.util.spec_from_file_location("deeprule", os.path.join(HERE, "rule.py"))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

OLD = dict(zip("sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a sw17_179a sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a".split(),
               (2, 12, 22, 28, 34, 46, 58, 70, 80, 92, 108, 120, 130, 146, 158, 172)))
NEW = dict(zip("sw19_241a sw19_241b sw19_243a sw19_244a sw19_245a sw19_248b sw19_250b sw19_253b sw19_253c sw19_254a sw19_255b sw19_255c sw19_259b".split(),
               (182, 195, 208, 218, 230, 240, 256, 268, 275, 285, 298, 311, 331)))


def tag(page, T):
    """As T-2258 development.py: the page runs on UTC hours of the day; the table clock is shifted onto the drawn trace."""
    x = np.concatenate(page["trace"])
    x = x[np.argsort(x[:, 0], kind="stable")]
    day = (T["utc"] + T["t"][0]) % 86400 - T["t"][0]
    off, d = min(shift(T, x[:, 0], x[:, 1], day + k * 86400, 90) for k in (-1, 0, 1))
    return off, dict(T, slow=np.sort(page["marks"]["slow"][:, 0]) - d)


def load(data):
    A, B, out = s148m(f"{data}/Manuscript_mtab_etab.Rd"), s160w(f"{data}/2019.Rdata"), {}
    for w, n in (OLD | NEW).items():
        T = (A if w in A else B)[w]
        off, T = tag(read(f"{data}/pages/{n}.svg"), T)
        if off <= 10:
            out[w] = T
    return out


def run(tables, deep=R.DEEP, use=("depth", "rise", "into", "clicking", "ago"), draws=20000):
    S = {}
    for w, T in tables.items():
        M = R.moments(T, deep)
        S[w] = M, R.expected(M, use), R.marked(T, M)
    return R.score(S, draws)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    tables, out = load(a.data), []
    out.append(f"development tags read: {len(tables)} ({', '.join(tables)})")
    out.append("score = expected minus seen minutes left in the dive, summed over cases; chance from 20,000 rolls\n" + R.HEAD)
    for deep in (50, 100, 200):
        R.line(f"deep >= {deep} m, full match", run(tables, deep), out)
    for drop in ("into", "clicking", "ago", "rise"):
        R.line(f"deep >= 100 m, without '{drop}' in the match", run(tables, 100, tuple(u for u in ("depth", "rise", "into", "clicking", "ago") if u != drop)), out)
    R.line("deep >= 100 m, depth and rise only", run(tables, 100, ("depth", "rise")), out)
    old = {w: t for w, t in tables.items() if w in OLD}
    R.line("deep >= 100 m, full match, 2016-2017 only", run(old), out)
    R.line("deep >= 100 m, full match, 2019 only", run({w: t for w, t in tables.items() if w in NEW}), out)
    s = run(tables)
    out.append("\nwhale, cases, minutes seen, expected: " + ", ".join(f"{w} {n} {x:.0f} {e:.1f}" for w, (n, x, e) in s["each"].items()))
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
