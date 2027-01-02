"""Exact endpoint compatibility and placement arithmetic, all times in seconds."""

from fractions import Fraction as F


MS2 = F(2, 1000)


def threshold(a, b, R, K):
    """Smallest overlap exceeded when the lower bound is strictly above R."""
    return max(K*b - a/R, K*R*b - a) / (K - 1)


def limit(A, B, delta, K, shared):
    """Least possible A/B, allowing independent uncertainty at four endpoints."""
    a, b = A[-1]-A[0]-2*delta, B[-1]-B[0]+2*delta
    assert min(a, b) > 0
    h = 0
    if shared:
        h = max(0, min(A[-1]-delta, B[-1]+delta) - max(A[0]+delta, B[0]-delta))
    return min(a / (K*b - (K-1)*h), (a + (K-1)*h) / (K*b))


def bounds(A, B, delta=MS2, K=2, shared=True):
    """Closed interval of attainable ratios."""
    return limit(A, B, delta, K, shared), 1 / limit(B, A, delta, K, shared)


def leftover_length(left, right, forbidden):
    """Length of an interval after subtracting a union of sorted intervals."""
    if right <= left:
        return F(0)
    size = right - left
    for lo, hi in forbidden:
        size -= max(0, min(right, hi) - max(left, lo))
        left = max(left, hi)
        if left >= right:
            break
    return size


def placement(A, B, r, q, delta, K):
    """Fraction failing after sliding the later onset and keeping both rhythms."""
    a, b = A[-1]-A[0], B[-1]-B[0]
    x, y = (F(0), a) if A[0] < B[0] else (-b, F(0))
    avoid = sorted((t-MS2, t+MS2)
                   for i in A for j in B for t in [i-A[0]-j+B[0]])
    allowed = leftover_length(x, y, avoid)
    if not allowed:
        return None
    # Both lower and reciprocal failures use intervals (T-b,a-T) in B-A.
    # The intervals nest, so take only the smallest active threshold.
    active = []
    for d, e, R in [(a, b, r*q*q), (b, a, q*q/r)]:
        u, v = d-2*delta, e+2*delta
        T = threshold(u, v, R, K)
        if T < 0:
            return F(1)
        if T < min(u, v):
            active.append(T)
    if not active:
        return F(0)
    T = min(active)
    return leftover_length(max(x, T-b), min(y, a-T), avoid) / allowed
