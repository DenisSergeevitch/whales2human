"""Order and reachability of an individual response, conditional on calibration."""
from anchors import extent


def delay_range(query, poly):
    lo, hi = extent(poly, query)
    return lo - query.travel[1] - query.error, hi - query.travel[0] + query.error


def classify(query, poly):
    lo, hi = delay_range(query, poly)
    if hi <= 0:
        reason = 'too_early'
    elif lo > query.horizon:
        reason = 'too_late'
    elif lo > 0 and hi <= query.horizon:
        reason = 'guaranteed'
    else:
        reason = 'possible'
    return {'id': query.name, 'lo_s': str(lo), 'hi_s': str(hi), 'status': reason}
