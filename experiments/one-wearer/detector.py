"""Frozen activity detector from #5733, with prefix checks on the two lists."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

CUTS = [200, 500, 1000, 2001]
EDGES = np.array([-30, -10, -3, 0, 3, 10])*1000


def features(ts, s):
    ms = s*1000
    bin_id = np.searchsorted(CUTS, np.diff(ts, prepend=-100000), side='right')
    bounds = ms[:, None]+EDGES
    counts = [np.diff(np.searchsorted(ts[bin_id == i], bounds), axis=1)
              for i in range(5)]
    loc = np.searchsorted(ts, ms)
    extended = np.r_[-10000, ts, (ms[-1]+10000)]
    return np.column_stack([np.stack(counts, axis=2).reshape(len(s), 25),
                            np.minimum(10000, ms-extended[loc]),
                            np.minimum(10000, extended[loc+1]-ms)]).astype(np.int32)


def overlap(rc, ts):
    return max(rc[0][0], ts[0])+120000, min(rc[-1][1], ts[-1])-120000


def train(tags, labels, clicks):
    x, y = [], []
    for k in tags:
        rc = labels[k]
        lo, hi = overlap(rc, clicks[k])
        s = 2*np.arange((lo+1999)//2000, hi//2000+1)
        if not len(s):
            print('empty training overlap', k)
            continue
        x.append(features(clicks[k], s))
        edges = np.asarray(rc).reshape(-1)
        y.append(np.searchsorted(edges, s*1000, side='right') % 2)
    target = np.concatenate(y)
    assert (len(x), len(target), target.sum()) == (18, 410085, 209348)
    print('training tags, dates, seconds, positives', len(x), len({k[:-1] for k in tags}),
          len(target), target.sum())
    print('training', *tags)
    model = HistGradientBoostingClassifier(
        loss='log_loss', learning_rate=.1, max_iter=80, max_leaf_nodes=15,
        min_samples_leaf=40, l2_regularization=1, early_stopping=False, random_state=0)
    return model.fit(np.vstack(x), target)


def runs(mask):
    change = np.diff(np.r_[0, mask, 0])
    return np.flatnonzero(change == 1), np.flatnonzero(change == -1)


def learned(mask):
    state = mask.copy()
    i, j = runs(~state)
    small = (i > 0) & (j < len(state)) & (j-i <= 2)
    state[i[small]] = state[j[small]-1] = True
    i, j = runs(state)
    return [(int(a)*1000, int(b)*1000) for a, b in zip(i, j) if b-a >= 4]


def rigid(ts):
    d = np.diff(ts)
    i, j = runs((d >= 200) & (d <= 2000))
    return [(int(ts[a]), int(ts[b])) for a, b in zip(i, j) if b-a >= 4]


class Record:
    """One local clock. Cache predictions only when their inputs precede issue."""
    def __init__(self, ts, last, model):
        self.ts, self.model = ts, model
        if model is not None:
            self.mask = self.infer(ts, 0, last//1000+1)
            self.spans = learned(self.mask)
        else:
            self.spans = rigid(ts)

    def infer(self, ts, first, stop):
        x = features(ts, np.arange(first, stop))
        return self.model.predict_proba(x)[:, 1] >= .5

    def before(self, t, fresh=False):
        ts = self.ts[:np.searchsorted(self.ts, t, side='right')]
        if self.model is None:
            return ts, rigid(ts)
        # Earlier features end 10 s after their second, so no change is possible
        # before this tail. Rebuild the tail and redo all run decisions.
        stop = t//1000+1
        first = 0 if fresh else max(0, stop-31)
        tail = self.infer(ts, first, stop)
        assert np.array_equal(tail[:-11], self.mask[first:stop-11])
        return ts, learned(np.r_[self.mask[:first], tail])
