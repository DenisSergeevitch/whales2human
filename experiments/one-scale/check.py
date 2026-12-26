"""Second program, no code shared with scale.py, standard library only.  python3 -I check.py REPO 
1. Do the counts in whales.csv stand on the pages?  2. Is the supply of each test the same with another way of drawing and testing?
REPO: a checkout of this project (the pages of theories/)."""
import csv, itertools, math, os, random, re, sys
here = os.path.dirname(os.path.abspath(__file__)); R = list(csv.DictReader(open(os.path.join(here, 'whales.csv'), encoding='utf-8'))); rnd = random.Random(7)
print('1. Counts on the pages'); miss = 0
for r in R:
    s = open(os.path.join(sys.argv[1], 'theories', r['folder'], r['page'] + '.md'), encoding='utf-8').read().replace('*', '').replace(',', '').replace('`', '')
    s = re.sub(r'\s+', ' ', s); has = lambda a: bool(re.search(r'(?<![\d/])%s ?(/|of) ?%s(?![\d/])' % tuple(a.split('/')), s))
    cells = [c for d in r['by_date'].split(';') for c in d.split()[1:] if '/' in c and '?' not in c and not c.endswith('/0')]
    a = [t for t in (r['with_cue'], r['without_cue']) if not has(t)]; b = [c for c in cells if not has(c)]
    if a or b: miss += 1; print('  %-16s %-22s not found as written: totals %s; by date %s' % (r['test'], r['page'], ' '.join(a) or '-', ' '.join(b) or '-'))
print('  %d of %d tests have every count on their page as written' % (len(R) - miss, len(R)))
print('2. Supply for half of the geese\'s link, tests with cases by date. Exact signs of whole dates, every case alike; 600 studies')
o = math.sqrt(17 * 27 / 30); inv = lambda x: 1 / (1 + math.exp(-x)); binom = lambda n, p: sum(rnd.random() < p for _ in range(n)) if n < 400 else max(0, min(n, round(rnd.gauss(n * p, math.sqrt(n * p * (1 - p))))))
first = {}
for l in open(os.path.join(here, 'output.txt')):
    m = re.match(r'  (\S+) +\S+ +(?:calls|moves) .*?x3\.91 +(\d+) /', l)
    if m: first[m.group(1)] = int(m.group(2))
enough = n = 0
for r in R:
    d = [x.split() for x in r['by_date'].split(';')] if r['by_date'] else []
    if not d or len(d[0]) != 3: continue
    c = [(int(a.split('/')[1]), int(b.split('/')[1])) for _, a, b in d]; c = [x for x in c if x[0] and x[1]]; y, m = map(int, r['without_cue'].split('/')); p = y / m if y else .5 / (m + 1); L = math.log(p / (1 - p)); hit = 0
    for _ in range(600):
        u = []
        for a, b in c:
            z = L + rnd.gauss(0, .5); q, w = binom(a, inv(z + math.log(o))), binom(b, inv(z)); u.append((q * b - w * a) / (a + b))
        T = sum(u); k = len(u)
        if k <= 8: s = [sum(e * v for e, v in zip(f, u)) for f in itertools.product((1, -1), repeat=k)]; pv = sum(x >= T - 1e-9 for x in s) / len(s)
        else: s = sum(sum(v if rnd.random() < .5 else -v for v in u) >= T - 1e-9 for _ in range(400)); pv = (s + 1) / 401
        hit += pv <= .05
    n += 1; enough += hit >= 480; first.setdefault(r['test'], -1)
    print('  %-16s %3.0f%%  (best of four in scale.py %d%%)' % (r['test'], hit / 6, first[r['test']]))
print('  enough by this one test: %d of %d' % (enough, n))
