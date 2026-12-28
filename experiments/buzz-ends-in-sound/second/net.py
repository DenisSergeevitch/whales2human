"""A small neural network, written out in NumPy: 34 numbers in, 64 and 32 units, one number out. Above 0: rather a click of this whale than not.

There are five of them. The days of the first list are dealt into five heaps, and each network has learned without one heap. A recording is read by the network that has not heard its day, and a day that is in no heap by the mean of all five.
nets.json holds them. It is not in this folder: plan.md says where it lies, and learn.py makes it anew."""
import json

import numpy as np

from four import HERE


def inputs(X):
    """The 23 numbers of a scene, and some of them against what is usual for this whale."""
    q = np.clip(X, -30, 180)
    return np.c_[q, q[:, :3] - q[:, [12]], q[:, 4:7] - q[:, [13]], np.abs(q[:, [3]]), np.abs(q[:, [7]]), np.log1p(q[:, [15]]), np.log1p(q[:, [15]]) - np.log1p(q[:, [22]]), q[:, [19]] - q[:, [20]]]


def run(net, X):
    h = ((inputs(np.asarray(X, np.float32)) - net["mu"]) / net["sd"]).astype(np.float32)
    for w, b in zip(net["w"][:-1], net["b"][:-1]):
        h = np.maximum(h @ w + b, 0)
    return (h @ net["w"][-1] + net["b"][-1])[:, 0]


def train(X, Y, weight, seed, epochs=20, sizes=(64, 32), batch=4096, rate=.002):
    """Adam on the logistic loss."""
    F = inputs(X)
    mu, sd = F.mean(0), F.std(0) + 1e-6
    F, r, size = ((F - mu) / sd).astype(np.float32), np.random.default_rng(seed), (F.shape[1], *sizes, 1)
    w = [r.normal(0, np.sqrt(2 / a), (a, b)).astype(np.float32) for a, b in zip(size[:-1], size[1:])]
    b = [np.zeros(k, np.float32) for k in size[1:]]
    m, v, n, rows, last = [np.zeros_like(q) for q in w + b], [np.zeros_like(q) for q in w + b], 0, np.arange(len(Y)), len(w) - 1
    for e in range(epochs):
        r.shuffle(rows)
        lr = rate * (1 - e / epochs) + 5e-5
        for i in range(0, len(rows), batch):
            k = rows[i:i + batch]
            h = [F[k]]
            for j in range(last):
                h.append(np.maximum(h[-1] @ w[j] + b[j], 0))
            z = (h[-1] @ w[last] + b[last])[:, 0]
            g = ((1 / (1 + np.exp(-np.clip(z, -30, 30))) - Y[k]) * weight[k] / len(k)).astype(np.float32)[:, None]
            gw, gb = [None] * (last + 1), [None] * (last + 1)
            for j in range(last, -1, -1):
                gw[j], gb[j] = h[j].T @ g, g.sum(0)
                if j:
                    g = (g @ w[j].T) * (h[j] > 0)
            n += 1
            for q, d, x, y in zip(w + b, gw + gb, m, v):
                x *= .9
                x += .1 * d
                y *= .999
                y += .001 * d * d
                q -= lr * (x / (1 - .9 ** n)) / (np.sqrt(y / (1 - .999 ** n)) + 1e-8)
    return dict(mu=mu, sd=sd, w=w, b=b)


def heaps(days, n=5, seed=7):
    order = sorted(set(days))
    return {order[i]: k % n for k, i in enumerate(np.random.default_rng(seed).permutation(len(order)))}


def save(nets, heap, path=HERE / "nets.json"):
    short = lambda a: [float(f"{v:.6g}") for v in np.ravel(a)]
    with open(path, "w") as f:
        f.write('{"heap": ' + json.dumps(heap) + ',\n"nets": [\n' + ",\n".join(json.dumps(dict(mu=short(x["mu"]), sd=short(x["sd"]), sizes=[len(x["mu"]), *(len(b) for b in x["b"])], w=[short(w) for w in x["w"]], b=[short(b) for b in x["b"]]), separators=(",", ":")) for x in nets) + "]}\n")


class Networks:
    def __init__(self, path=HERE / "nets.json"):
        z = json.load(open(path))
        self.heap, self.nets = z["heap"], []
        for x in z["nets"]:
            s = x["sizes"]
            self.nets.append(dict(mu=np.array(x["mu"]), sd=np.array(x["sd"]), w=[np.array(w, np.float32).reshape(a, b) for w, a, b in zip(x["w"], s[:-1], s[1:])], b=[np.array(b, np.float32) for b in x["b"]]))

    def of(self, day):
        """The networks that may read this day."""
        return [self.nets[self.heap[day]]] if day in self.heap else self.nets
