"""Reads the recordings of the version 4 test once more, with the mended finder in the place of version 4. Same sound, same questions, same tables.

    python3 read41.py atlantic|islands LIST OUT [PROCESSES]        python3 read41.py tables OUT FOLDER

As ../echo-version-4/read4.py, and only this differs:
 - "new" is find41() of mended4.py, in finding and in the cleaning. Its look backwards uses weights that were taught without the recording.
 - For false lines all three finders get sounds shaken by up to 40 ms. The test had 20 ms, which leaves a smear of strong echoes.
"""
import sys
import numpy as np
import mended4 as m4, read4 as r, finder4 as f, take_out4

NOW = [None]                                                     # the recording that is read, for the weights


def shaken(z, seed):
    n = len(z["L"]) / r.l.FB; t = z["t"] + np.random.default_rng(seed).uniform(-m4.BY, m4.BY, len(z["t"])); o = np.argsort(t); return dict(L=z["L"], t=np.clip(t[o], 0, n - .01), s=z["s"][o])


def find(z, old=None): return m4.find41(z, old, NOW[0])


def look(z, seed):
    if r.short(z): return {k: [] for k in r.SETS}, {k: 0 for k in (*r.SETS, "tested")}, dict(tested=0, doubted=0)
    first = r.rs.find(z); N, sure, C, _ = m4.find41(z, first, NOW[0], more=True); L = dict(first=r.early(first), old=r.early(r.lt.look(z)[0]), new=r.early(N)); y = shaken(z, seed); S = dict(first=len(r.early(r.rs.find(y))), old=len(r.early(r.lt.look(y)[0])), new=len(r.early(m4.drop(m4.lines41(z, name=NOW[0], lot=seed), C))) if sure else 0)
    n = len(r.early(r.lt.look(shaken(z, seed + 1))[0])); ok = n < f.FEW or n <= f.DOUBT * len(L["old"]); S["tested"] = S["old"] if ok else 0; return L, S, dict(tested=len(L["old"]) if ok else 0, doubted=int(not sure))


def atlantic(j): NOW[0] = f"a_{j[0]['recorder']}_{j[0]['stamp']}"; return ATLANTIC(j)
def island(j): NOW[0] = f"i_p_{j[0]['deployment']}_{r.w.stamp(j[0]['file'])}_00"; return ISLAND(j)


ATLANTIC, ISLAND = r.one_atlantic, r.one_island
r.look, r.one_atlantic, r.one_island, take_out4.finder4 = look, atlantic, island, type("mended", (), dict(find4=staticmethod(find), sounds=staticmethod(f.sounds)))
if __name__ == "__main__": r.main(*sys.argv[1:])
