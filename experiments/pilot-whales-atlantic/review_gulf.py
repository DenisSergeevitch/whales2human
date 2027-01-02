#!/usr/bin/env python3
"""Reviewer's check, chosen after the score: do the two tables call the same thing "a piece with clicks"? The Gulf table of T-2752 lists single clicks, the Atlantic one hardly anything under 40.
Counts Gulf pieces only from a floor of clicks upwards and scores T-2752's visits again with the reviewer's own program.

  python3 -I review_gulf.py R6.x805.000.0016.zip R4.x267.180.0012.zip > results/review_gulf.txt      both from GRIIDC, see T-2752"""
import importlib.util, os, re, sys, zipfile
import numpy as np
s = importlib.util.spec_from_file_location('rc', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'review_check.py')); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
sec = lambda t: int(np.datetime64(t[:19], 's').astype('int64')); A = sec('2010-05-01T00:00:00') // 300; N = sec('2017-09-01T00:00:00') // 300 - A
RX = re.compile(r'<Detection>\s*<Start>([^<]+)</Start>\s*<Count>([^<]*)</Count>(.*?)</Detection>', re.S)


def gulf(vz, sz):
    """Mississippi Canyon: sperm whale clicks (nan unless 299 s kept and inside the visitors' effort), pilot whale clicks, deployment"""
    c = np.full(N, np.nan); p = np.zeros(N); dep = np.zeros(N, int)
    with zipfile.ZipFile(sz) as z:
        for n in z.namelist():
            if n.startswith('MC_Sperm'):
                for a, x, b in RX.findall(z.read(n).decode('utf8', 'replace')):
                    if float(re.search(r'<Bin_Effort_sec>([^<]*)<', b).group(1)) >= 299: c[round(sec(a) / 300) - A] = float(x)
    with zipfile.ZipFile(vz) as z:
        for n in z.namelist():
            m = re.match(r'XML2/Gmsp_MC_(\d+)', n)
            if not m: continue
            t = z.read(n).decode(); a, b = map(sec, re.search(r'<Effort>\s*<Start>([^<]+)</Start>\s*<End>([^<]+)</End>', t).groups()); dep[max(-(-a // 300) - A, 0):b // 300 - A] = int(m.group(1))
            for u, x, _ in RX.findall(t): p[round(sec(u) / 300) - A] += float(x)
    c[dep == 0] = np.nan; return c, p, dep


c, p, dep = gulf(*sys.argv[1:3]); ok = ~np.isnan(c); print('Gulf, Mississippi Canyon')
for name, z in (('sperm', c[ok]), ('pilot', p)): z = z[z > 0]; print(f'  {name}: smallest count {z.min():.0f}, 1, 5, 50% points {np.percentile(z, [1, 5, 50]).round(1)}, share of heard pieces under 50 clicks {np.mean(z < 50):.3f}')


def go(name, sperm, pilot):
    D = {'HAT': dict(sperm=sperm, busy=p, dep=dep)}; R, _ = C.run(D, {'HAT': C.bouts(pilot)[0]}, sites=['HAT']); C.tell(f'{name} (sperm whales in {np.nanmean(np.where(ok, sperm > 0, np.nan)):.3f} of pieces)', R)


cut = lambda x, lo: np.where(np.isnan(x), np.nan, np.where(x >= lo, x, 0)); go('  as in T-2752, any click', c, p)
for lo in (17, 40, 50, 75, 100): go(f'  a sperm whale piece needs at least {lo} clicks', cut(c, lo), p)
for lo in (40, 50): go(f'  the same floor of {lo} for pilot whale visits too', cut(c, lo), cut(p, lo))
