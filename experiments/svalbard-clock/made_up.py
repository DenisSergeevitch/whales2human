"""Made-up whales on the real recording hours. No outcome of the table is read.

    python3 -I made_up.py hours.csv folder/ table SCENARIO    write a made-up presence.xlsx for score.py
    python3 -I made_up.py hours.csv folder/ rates SEED RUNS   how often the two tests say yes

hours.csv: location,year,month,dttime of the table, without its last column. folder/: hourly Alaska counts,
experiments/killer-whale-visits/hourly (Posdaljian et al. 2024). Real visits are cut there at a random hour of the day."""
import csv, datetime as dt, glob, os, sys, zipfile
from collections import defaultdict
from math import comb
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score

# odds of hearing whales around noon against midnight that are planted: (day and night, polar night)
SCENARIOS = {'none': (1, 1), 'autumn only': (2.5, 1), 'both': (2.5, 2.5), 'reversed': (.4, 1), 'small': (1.8, 1), 'small, both': (1.8, 1.8)}

WHALES = (8, 9, 10, 11, 12, 1)      # the paper reports no whales at Eastern Fram Strait from February to April


def alaska(folder):
    """Chance that ten minutes of an hour hold clicks, from its twelve five-minute counts."""
    S = defaultdict(dict)
    for f in sorted(glob.glob(os.path.join(folder, '*.csv'))):
        for r in csv.DictReader(open(f)):
            if float(r['Effort_Bin']) >= 11:
                t = dt.datetime.strptime(r['tbin'], '%m/%d/%Y %H:%M')
                k = min(12, int(float(r['Count_Bin'])))
                S[os.path.basename(f)[:-4].split('-')[0]][round((t - score.EPOCH).total_seconds() / 3600)] = 1 - comb(12 - k, 2) / 66
    out = []
    for d in S.values():
        a = np.full(max(d) - min(d) + 1, np.nan)
        a[np.array(list(d)) - min(d)] = list(d.values())
        out.append(a)
    return out


def visits_on(c, A, rng, planted, share=(.10, .55)):
    """Lay cut-outs of the Alaska record over each season of each deployment, then plant the noon odds."""
    heard = np.zeros(len(c['utc']), int)
    month = (np.datetime64('1899-12-30') + (c['utc'] // 24).astype(int)).astype('datetime64[M]').astype(int) % 12 + 1
    for n in np.unique(c['deployment']):
        for s in (0, 2):
            k = np.flatnonzero((c['deployment'] == n) & (c['season'] == s) & np.isin(month, WHALES))
            for part in np.split(k, np.flatnonzero(np.diff(c['utc'][k]) > 24) + 1):
                if len(part) < 48:
                    continue
                t = c['utc'][part] - c['utc'][part[0]]
                while True:
                    a = A[rng.integers(len(A))]
                    if len(a) <= t[-1] + 1:
                        continue
                    w = a[rng.integers(0, len(a) - t[-1]) + t]
                    if np.isnan(w).mean() < .02 and share[0] <= np.nanmean(w) <= share[1]:
                        break
                y = rng.random(len(part)) < np.nan_to_num(w)
                q, noon = planted[s // 2], (c['solar'][part] >= 6) & (c['solar'][part] < 18)
                if q != 1:                                  # thin the weaker half until its odds are 1/q of the other's
                    p = y.mean()
                    weak = p / (q + p * (1 - q)) if q > 1 else p / (1 / q + p * (1 - 1 / q))
                    y &= ~((noon if q < 1 else ~noon) & (rng.random(len(part)) < 1 - weak / p))
                heard[part] = y
    return heard


def hours(path):
    T = defaultdict(dict)
    for r in csv.DictReader(open(path)):
        T[r['location']][round(float(r['dttime']) * 24)] = 0
    return T


def write(table, path):
    esc = '<?xml version="1.0"?>'
    m = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    words = ['location', 'year', 'month', 'dttime', 'sperm_whale'] + sorted(table)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('xl/sharedStrings.xml', esc + '<sst %s>' % m + ''.join('<si><t>%s</t></si>' % w for w in words) + '</sst>')
        rows = ['<row>' + ''.join('<c r="%s1" t="s"><v>%d</v></c>' % (l, i) for i, l in enumerate('BCDEF')) + '</row>']
        n = 1
        for s in table:
            for h, x in table[s].items():
                n += 1
                rows.append('<row><c r="B%d" t="s"><v>%d</v></c><c r="E%d"><v>%r</v></c><c r="F%d"><v>%d</v></c></row>'
                            % (n, words.index(s), n, h / 24, n, x))
        z.writestr('xl/worksheets/sheet1.xml', esc + '<worksheet %s><sheetData>' % m + ''.join(rows) + '</sheetData></worksheet>')


if __name__ == '__main__':
    T, A = hours(sys.argv[1]), alaska(sys.argv[2])
    c = score.lay_out(T, score.MAIN)
    if sys.argv[3] == 'table':
        rng = np.random.default_rng(7)
        for s in score.SITES:
            w = score.lay_out(T, s)
            for h, x in zip(w['utc'], visits_on(w, A, rng, SCENARIOS[sys.argv[4]])):
                T[s][h] = int(x)
        write(T, 'made-up.xlsx')
        sys.exit()
    rng, runs = np.random.default_rng(int(sys.argv[4])), int(sys.argv[5])
    use = c['season'] != 1
    c = score.pick(c, use)
    in_months = np.isin((np.datetime64('1899-12-30') + (c['utc'] // 24).astype(int)).astype('datetime64[M]').astype(int) % 12 + 1, WHALES)
    print('solar days from August to January: day and night %d, of polar night %d' % tuple(len(np.unique(c['day'][(c['season'] == s) & in_months])) for s in (0, 2)))
    for name, planted in SCENARIOS.items():
        got = []
        for _ in range(runs):
            c['heard'] = visits_on(c, A, rng, planted)
            r = score.three(c)
            d, p, q = r['day and night'], r['polar night'], r['ratio of the two']
            got.append([d.get('log', np.nan), p.get('log', np.nan), d.get('low', 0) > 1, d.get('high', 9) < 1, d.get('high', 9) < 2,
                        p.get('low', 0) > 1 or p.get('high', 9) < 1, q.get('low', 0) > 1 or q.get('high', 9) < 1,
                        d.get('low', 0) > 1 and q.get('low', 0) > 1, 'log' not in d])
        g = np.array(got, float)
        print('%-12s planted odds %.1f %.1f | median odds %.2f %.2f | yes %.3f reversed %.3f | below 2: %.2f | polar night off 1: %.3f |'
              ' seasons differ %.3f | both tests yes %.3f | abstain %.2f' % ((name,) + planted + (np.exp(np.nanmedian(g[:, 0])), np.exp(np.nanmedian(g[:, 1])))
                                                                             + tuple(g[:, 2:].mean(0))))
