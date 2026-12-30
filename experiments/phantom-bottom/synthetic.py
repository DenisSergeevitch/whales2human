"""Check the inequalities on simulated paths. No field data or fitting."""
import numpy as np


def norm(v):
    return np.linalg.norm(v, axis=1)


def run():
    rng = np.random.default_rng(20261227)
    n = 100_000

    def draw(radius):
        return rng.uniform(-radius, radius, size=(n, 3))

    # Positive depth down. Use the actual separation as the length bound.
    x = draw(10000)
    x[:, 2] = rng.uniform(500, 5000, n)
    rear = draw(50)
    rear[:, 2] = rng.uniform(0, 20, n)
    step = draw(1)
    step *= (rng.uniform(0, 43, n)/norm(step))[:, None]
    step[:, 2] *= .05
    front = rear+step
    source = draw(20000)
    source[:, 2] = rng.uniform(0, 5000, n)
    length = norm(front-rear)
    k = x[:, 2]-np.maximum(rear[:, 2], front[:, 2])
    d, f = norm(rear-source), norm(front-source)
    p = norm(source-x)+norm(rear-x)-d
    q = norm(source-x)+norm(front-x)-f
    diff = abs(np.sqrt(p)-np.sqrt(q))
    limit = length/np.sqrt(2*k)
    a = np.maximum(0, k-p/2-length)
    tighter = limit*np.sqrt(1-a/(d+length))
    assert np.all(diff <= limit)
    assert np.all(diff <= tighter)
    assert np.all(x[:, 2]-source[:, 2] <= p*(2*d+p)/(4*k))
    print('point checks', n, 'largest fractions of limits',
          round(max(diff/limit), 6), round(max(diff/tighter), 6))

    normal = draw(1)
    normal[:, 2] = abs(normal[:, 2])+.05
    normal /= norm(normal)[:, None]
    offset = rng.uniform(2000, 5500, n)

    def clearance(v):
        return offset-(v*normal).sum(axis=1)

    z = clearance(source)
    image = source+2*z[:, None]*normal
    r, t = norm(rear-image), norm(front-image)
    use = (f+t >= d+r) & (z > 0)
    assert np.all(clearance(rear) > 0) and np.all(clearance(front) > 0)
    h = clearance(rear)/normal[:, 2]
    tan = np.hypot(normal[:, 0], normal[:, 1])/normal[:, 2]
    b = np.maximum(rear[:, 2]-front[:, 2], 0)
    cap = 1+(b+length*tan)/h
    assert np.all((t-f)[use]/(r-d)[use] <= cap[use]+1e-8)
    print('plane checks with positive clearance and ordered sums', use.sum())


if __name__ == '__main__':
    run()
