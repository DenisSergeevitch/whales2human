"""Ceilings on the clean-opening yield of the scoring dates, from the replay's own outputs.
usage: python3 -I ceilings.py O   (reads O/by_date.csv and O/inject/inj_*.json; prints only)

- dev rate: clean openings a minute on 2 April 1990 (the tuning date) applied to every scoring minute;
- 20 March 1984 rate: the one clean scoring-date opening per its four-channel minutes;
- perfect separator: 2 April's eligible openings divided by the separator's recovery of fully
  detected synthetic trains (v4 intact / det9), kept at 2 April's observed clean share; applied to
  every scoring minute as if all were as sparse as 2 April, then at each date's own random-placement
  free share (exp(-lambda x 0.37 s), lambda as in aggregate.py), and with 1995 at 2 April's share;
- perfect detection too: the 18 separated scoring-date openings divided by v4 intact / injected,
  kept at the scoring dates' observed clean share;
- the exploratory 5 ms detector spacing of the second gate (not replayed: on two development groups it
  raised fully detected injected trains from 17 to 21) applied to both perfect-separator ceilings;
- each scoring date's attributed detection rate relative to 2 April's.
The gate needs 45 clean openings on at least 4 dates with 5 each."""
import csv, glob, json, math, os, sys
O = sys.argv[1]
rows = {r['date']: r for r in csv.DictReader(open(os.path.join(O, 'by_date.csv')))}
inj = [json.load(open(f))['gate2'] for f in sorted(glob.glob(os.path.join(O, 'inject', 'inj_*.json')))]
n, det9, intact = (sum(d[k] for d in inj) for k in ('n', 'det9', 'intact'))
dev = rows['02-Apr-1990']; sc = [r for r in rows.values() if r['role'].startswith('score')]
mins = {r['date']: float(r['minutes']) for r in sc}; M = sum(mins.values())
def lam(r):
    return float(r['ref_clicks_per_min']) * float(r['attributed']) / 60
def free(r):
    return math.exp(-lam(r) * 0.37)
def show(label, per):
    tot = sum(per.values())
    print(f'{label}: {tot:.1f} clean on the scoring dates, dates with 5 or more {sum(v >= 5 for v in per.values())}',
          '|', ' '.join(f'{d} {v:.1f}' for d, v in per.items()))
r_dev = int(dev['elig_clean']) / float(dev['minutes'])
show(f'at the 2 April rate ({r_dev:.3f}/min)', {d: r_dev * m for d, m in mins.items()})
m20 = rows['20-Mar-1984']; r20 = int(m20['elig_clean']) / float(m20['minutes'])
show(f'at the 20 March 1984 rate ({r20:.3f}/min)', {d: r20 * m for d, m in mins.items()})
rec = intact / det9; el_perf = int(dev['elig']) / rec; share = int(dev['elig_clean']) / int(dev['elig'])
r_perf = el_perf * share / float(dev['minutes'])
print(f'perfect separator on 2 April: recovery {intact}/{det9} = {rec:.3f}, eligible {el_perf:.1f}, '
      f'clean share {share:.3f}, clean {el_perf * share:.1f} ({r_perf:.3f}/min)')
show('perfect separator, every scoring minute as sparse as 2 April', {d: r_perf * m for d, m in mins.items()})
e_rate = el_perf / float(dev['minutes'])
own = {r['date']: e_rate * free(r) * mins[r['date']] for r in sc}
show("perfect separator at each date's own density", own)
own95 = dict(own); own95['27-Apr-1995'] = e_rate * free(dev) * mins['27-Apr-1995']
show('the same with 1995 at the 2 April density', own95)
sep18 = sum(int(r['elig']) for r in sc)
DET5 = 21 / 17   # second gate, exploratory, groups 9000800C-F and 90009002-5, not replayed
sparse = {d: r_perf * m for d, m in mins.items()}
show('with the 5 ms spacing (x21/17), every scoring minute as sparse as 2 April', {d: v * DET5 for d, v in sparse.items()})
show("with the 5 ms spacing (x21/17), at each date's own density", {d: v * DET5 for d, v in own.items()})
print('attributed rate relative to 2 April:', ' '.join(f"{r['date']} x{lam(r) / lam(dev):.2f}" for r in sc))
cl18 = sum(int(r['elig_clean']) for r in sc); all_perf = sep18 / (intact / n)
print(f'perfect detection and separation: {sep18} separated openings / ({intact}/{n}) = {all_perf:.1f}, '
      f'at the scoring dates\' observed clean share ({cl18}/{sep18}) {all_perf * cl18 / sep18:.1f} clean')
