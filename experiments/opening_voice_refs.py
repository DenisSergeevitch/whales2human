"""T-684. Look for recurring waveforms without using focal labels as references."""
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from statistics import median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opening_voice as voice


def duplicate(c, calls):
    return any(len(c.times) == len(d.times) and
               max(abs(np.diff(c.times)-np.diff(d.times))) <= 120 for d in calls)


def recurrence(target, pool, clips, different):
    if len(clips[target]) < 3:
        return None
    scores = []
    for c in pool:
        if c.file[5] != target.file[5] or len(clips[c]) < 3:
            continue
        if different and len(c.times) == len(target.times):
            continue
        scores.append(float(np.median(voice.matrix(clips[c], clips[target]))))
    return sorted(scores)[-3] if len(scores) >= 3 else None


def vote(a, b):
    if a is None or b is None or max(a, b) < .70 or abs(a-b) < .10:
        return "?"
    return "a" if a > b else "b"


def level(c, waves):
    return median(max(abs(waves[c.file][t-60:t+61])) for t in c.times)


def evaluate(pairs, answers, labels):
    truth = {p: ("-", "b", "a", "+")[2*labels[p[0]]+labels[p[1]]] for p in pairs}
    groups = [[p for p in pairs if p[0].file == w and truth[p] in "ab"]
              for w in sorted({a.file for a, _ in pairs})]

    def count(group, a_class):
        return Counter("skip" if answers[p] == "?" else
                       "hit" if (answers[p] == "a") == (p in a_class)
                       else "miss" for p in group)

    def net(c):
        return c["hit"]-c["miss"]

    observed, distributions = Counter(), []
    for g in groups:
        a_class = [p for p in g if truth[p] == "a"]
        result = count(g, a_class)
        observed.update(result)
        print(g[0][0].file, dict(result), end=" ")
        distributions.append([net(count(g, alt)) for alt in combinations(g, len(a_class))])
    at_least = sum(sum(s) >= net(observed) for s in product(*distributions))
    print("net", net(observed), "as good", at_least, "of", np.prod(list(map(len, distributions))),
          "neither assigned", sum(truth[p] == "-" and answers[p] != "?" for p in pairs))


def main(folder):
    waves, labels = voice.read(folder)
    pairs = voice.linked(list(labels))
    files = {c.file for p in pairs for c in p}
    linked_files = [c for c in labels if c.file in files]
    refs = [c for c in labels if c.file not in files and not duplicate(c, linked_files)]
    print("reference candidates", len(labels)-len(linked_files), "after duplicate check", len(refs))
    for mode in ("primary", "clean"):
        clips = {}
        for file in sorted(waves):
            stats = Counter()
            series = [c for c in labels if c.file == file]
            for c in series:
                clips[c] = voice.snippets(c, waves, labels, mode, stats)
            print(mode, file, "usable calls", sum(len(clips[c]) >= 3 for c in series),
                  "/", len(series), dict(stats))
        for different in ([False, True] if mode == "primary" else [False]):
            print(mode, "different lengths only", different)
            answers = {}
            for p in pairs:
                scores = [recurrence(c, refs, clips, different) for c in p]
                answers[p] = vote(*scores)
                print(p[0].file, *(c.row for c in p), answers[p],
                      *["-" if s is None else f"{s:.4f}" for s in scores],
                      "usable", *(len(clips[c]) for c in p))
            evaluate(pairs, answers, labels)
        if mode == "primary":
            # Use median raw absolute peak over all marks, without a recurrence gate.
            loud = {}
            for a, b in pairs:
                x, y = level(a, waves), level(b, waves)
                loud[a, b] = "a" if x > y else "b" if x < y else "?"
            print("level votes in pair order", "".join(loud.values()))
            evaluate(pairs, loud, labels)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
