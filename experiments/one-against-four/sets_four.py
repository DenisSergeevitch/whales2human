#!/usr/bin/env python3
"""Of how many each percentage speaks. After the count and after the review of #4255 by @DenisSergeevitch, so it has no vote.

    python3 sets_four.py new known

The four microphones cannot judge every click, every line and every minute. Here is for each number of the page what was judged, what was left out,
and what the number would be if everything left out went against us.
"""
import sys
import blind_four as b, count_four as c


def of(a, n): return f"{a:,} of {n:,} = {100 * a / n:.1f} of 100"


def main(folder):
    d = c.Tables(folder); print(f"\n{folder}"); s = lambda k: sum(int(r[k]) for r in d.cleaned); echo, straight, other = s("echoes"), s("straight"), s("others"); n = echo + straight + other; assert n == s("clicks")
    print(f"clicks on the list, first 375 s of {len(d.cleaned)} clean recordings: {n:,}\n  an echo, the four say: {of(echo, n)}, taken off {of(s('echoes_new'), echo)}\n  straight, the four say: {of(straight, n)}, taken off {of(s('straight_new'), straight)}\n  not known: {of(other, n)}, taken off {of(s('others_new'), other)}")
    x, y = s("straight_new"), s("others_new"); print(f"  taken off in all: {of(x + y + s('echoes_new'), n)}; of these an echo {s('echoes_new'):,}, straight {x:,}, not known {y:,}\n  straight clicks lost if every unknown click taken off had been straight and every unknown one left an echo: {of(x + y, straight + y)}")
    L = [r for r in d.lines if r["look"] == "2" and c.rec(r) in d.clean and c.place(r) in c.ASKED]; right = [r for r in L if r["answer"] != "-1"]; late = [r for r in L if r["answer_late"] != "-1"]; both = [r for r in right if r["answer_late"] != "-1"]; yes = lambda R, k: sum(r[k] == "1" for r in R)
    print(f"lines, clean recordings of Blake, Savannah, Wilmington: {len(L):,}\n  cannot be asked (fewer than 8 pairs of sounds): {len(L) - len(right)}; 100 ms later {len(L) - len(late)}\n  from straight above: {of(yes(right, 'answer'), len(right))}; 100 ms later {of(yes(late, 'answer_late'), len(late))}\n  the lines that can be asked at both delays: {of(yes(both, 'answer'), len(both))}; 100 ms later {of(yes(both, 'answer_late'), len(both))}\n  if every line that cannot be asked were false: {of(yes(right, 'answer'), len(L))}")
    M = d.minutes; K = [r for r in M if float(r["ms"]) >= 26]; f = lambda R: sum(int(r["found_twice"]) for r in R); print(f"whale-minutes that the four know, all recordings: {len(M):,}\n  delay under 26 ms, not counted: {len(M) - len(K)}\n  found by one microphone: {of(f(K), len(K))}; of all {of(f(M), len(M))}")
    for name, single in (("one whale", True), ("one whale or more", False)):
        W, m = b.whales(d, single); print(f"minutes in which the four know {name}, clean recordings of the three places: {m['minutes']}\n  one microphone has a line: {of(m['line'], m['minutes'])}\n  it is that whale's: {of(m['right'], m['line'])}; of all these minutes {of(m['right'], m['minutes'])}")
    A = [r for r in M if c.rec(r) in d.clean and c.place(r) in c.ASKED]; W = {(*c.rec(r), r["whale"]) for r in A}; print(f"whales that the four know there: {len(W)}, with a distance by one microphone, helped as in the plan: {of(len([r for r in c.distances(d) if c.place(r) in c.ASKED]), len(W))}")
    q = lambda k: sum(int(r[k]) for r in d.four); print(f"all four cleaned, {len(d.four)} recordings, straight clicks at the start: {q('straight'):,}\n  still heard: {of(q('straight_after'), q('straight'))}\n  of these from the same direction: {of(q('within_1'), q('straight_after'))}; of all at the start {of(q('within_1'), q('straight'))}")


if __name__ == "__main__": print(__doc__.split("\n")[0]); [main(f) for f in sys.argv[1:]]
