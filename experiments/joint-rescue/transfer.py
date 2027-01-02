"""Descriptive return to the already observed jitter.py panels. No fitting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import field_features as ff
import jitter
import numpy as np


def batch(key):
    tag, i = key
    raw, delay, err = zip(*(jitter.draw(tag,k) for k in range(i,i+5)))
    # Common negative and positive, then independent negative and positive.
    a = ff.features(np.concatenate(raw),np.repeat(delay,4,axis=0))
    assert a.shape==(20,308) and np.isfinite(a).all() and max(err)<=1.e-5
    return a


def replay(models, cut, pool):
    """Reuse the exact four fitted models and their four original thresholds."""
    from free_test import scores, NAMES
    assert tuple(NAMES)==('Track','Refit','Wide','Last82')
    assert [m.n_features_in_ for m in models]==[206,206,308,82]
    assert cut[0]==jitter.track.CUT[1]
    reference = {
        "N": [(20,13,319,1510),(16,9,164,1403),(209,54)],
        "V": [(16,6,182,1146),(18,6,107,1024),(116,41)]
    }
    print("Post hoc return to jitter.py with fixed cuts", *(f"{v:.17g}" for v in cut))
    print("OLD panel arm rule FP weak_FP weak_hits strong_hits caps",
          "negative_21st minus_fixed min_cut_for_both_caps")
    for t in "NV":
        jobs = [(t,i) for i in range(170000,174000,5)]
        z = np.concatenate(pool.map(batch,jobs,chunksize=2))
        s = scores(models,z).reshape(4000,2,2,4)
        votes = s > cut
        for arm,label in enumerate(('common','independent')):
            for j,name in enumerate(NAMES):
                bg = s[:,arm,0,j]
                neg, hit = votes[:,arm,:,j].T
                counts = (int(neg.sum()), int(neg[::2].sum()),
                          int(hit[::2].sum()), int(hit[1::2].sum()))
                assert counts==jitter.track.counts(votes[:,arm,:,j].ravel())
                if j==0:
                    assert counts==reference[t][arm], (t,label,counts)
                passed = counts[0]<=40 and counts[1]<=20
                # Descriptive negative ranks only. No replacement cutoff is applied.
                ordered = np.sort(bg)
                rank = ordered[-21]
                limit = max(ordered[-41], np.sort(bg[::2])[-21])
                assert (limit<=cut[j])==passed
                print("OLD",t,label,name,*counts,passed,
                      *(f"{v:.8f}" for v in (rank,rank-cut[j],limit)))
        for j,name in enumerate(NAMES):
            a,b = votes[::2,:,1,j].T
            win,loss = int((a&~b).sum()), int((b&~a).sum())
            assert win-loss==a.sum()-b.sum()
            if j==0:
                assert (win,loss)==reference[t][2]
            print("WEAK",t,name,"common_only independent_only gap_pp",
                  win,loss,f"{(win-loss)/20:.3f}",flush=True)
    print("Track counts and weak discordances reproduced on both old panels.")


if __name__ == '__main__':
    import argparse
    from multiprocessing import Pool
    import free_test
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, default=2)
    with Pool(parser.parse_args().jobs) as pool:
        def get(t, arm, i, n):
            return ff.compute(pool, t, arm, i, n)
        models, cut = free_test.train(get)
        replay(models, cut, pool)
