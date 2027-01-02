"""A shared witness for all responses, respecting the open lower endpoint."""
from anchors import fit, constrain
from lags import classify, delay_range
from region import interior


def witness(queries, poly):
    # Intersect closed slabs first. Strict inequalities are checked below.
    for q in queries:
        lower = q.travel[0] - q.error
        upper = q.horizon + q.travel[1] + q.error
        poly = constrain(poly, q, (lower, upper))
        if not poly:
            return None
    # A face containing a relative-interior point contains the entire region.
    # Thus a zero upper lag here cannot be made positive by another clock.
    point = interior(poly)
    lags = {}
    for q in queries:
        lo, hi = delay_range(q, [point])
        chosen = min(hi, q.horizon)
        if chosen <= 0:
            return None
        if chosen < lo:
            raise ArithmeticError('lost the upper horizon constraint')
        lags[q.name] = str(chosen)
    return {'offset_s': str(point[0]), 'drift_ppm': str(point[1]), 'lag_s': lags}


def evaluate(trial):
    poly, failed = fit(trial)
    if failed is not None:
        return {'joint': 'inconsistent_anchors', 'empty_at': failed, 'cases': []}
    cases = [classify(q, poly) for q in trial.queries]
    clock = witness(trial.queries, poly)
    status = 'impossible' if clock is None else 'possible'
    if clock and all(x['status'] == 'guaranteed' for x in cases):
        status = 'guaranteed'
    return {'joint': status, 'cases': cases, 'witness': clock}
