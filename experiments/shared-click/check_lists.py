"""Do the lists that `shared_click.py lists` rewrote name the same codas as before? python3 check_lists.py OUT drop CHECKOUT     in the root of an unchanged checkout

OUT is the folder of `make`, CHECKOUT the throwaway one. Compares the rows behind each entry by recording, time, clicks and first gaps. Takes nothing from shared_click.py.
"""
import sys
import pandas as pd

out, kind, there = sys.argv[1:]
FILES = {"S19A": "S19A/dswp-2014-2016-retagged-maor-2025.csv", "dialogues": "S01/sperm-whale-dialogues.csv", "DominicaCodas": "S01/DominicaCodas.csv"}
CONTEXT, DIVES, STARTS = "experiments/galapagos-ocean/extensions/dominica/retag_context.csv", "experiments/dive-events.csv", "experiments/paired-starts.csv"
old, new = ({t: pd.read_csv(f"{out}/{k}/{f}", low_memory=False) for t, f in FILES.items()} for k in ("whole", kind))


def codas(table, lines):
    names = [c for c in ("REC", "Tag", "TsTo", "nClicks", "Whale", "ICI1", "ICI2", "ICI3", "codaNUM2018") if c in table]
    return list(map(tuple, table.loc[[int(n) - 2 for n in lines], names].astype(str).to_numpy()))


def compare(name, table, before, after, columns):
    """An entry must stay if all its codas are still there, and must show the same codas"""
    here = set(codas(new[table], range(2, len(new[table]) + 2)))
    number = lambda d: d[pd.concat([d[c].astype(str).str.isdigit() for c in columns], axis=1).all(axis=1)]
    was, now = (set(zip(*(codas(t[table], number(d)[c]) for c in columns))) for t, d in ((old, before), (new, after)))
    print(f"{kind}: {name} {table}: {len(before)} entries, {len(after)} left. All show the same codas as before: {now <= was}. None is missing: {now == {x for x in was if set(x) <= here}}")


a, b = (pd.read_csv(f"{x}/tools/coda-pairs.csv") for x in (".", there))
for t in FILES:
    compare("coda-pairs.csv", t, a[a.table == t], b[b.table == t], ["line", "other_line"])
compare("retag_context.csv", "S19A", pd.read_csv(CONTEXT), pd.read_csv(f"{there}/{CONTEXT}"), ["row"])
compare("dive-events.csv", "dialogues", pd.read_csv(DIVES), pd.read_csv(f"{there}/{DIVES}"), ["dialogue_row"])
compare("paired-starts.csv", "dialogues", pd.read_csv(STARTS, dtype=str), pd.read_csv(f"{there}/{STARTS}", dtype=str), ["earlier", "later"])
