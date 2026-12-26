"""Audit of the first estimate. Never mix the old mark definition with the new one."""
from collections import defaultdict

import numpy as np

from cohort import write_csv
from model import Fit, covariates, group_summary, interval, pct


def contributions(f, theta):
    # The within-session coefficient is a weighted mean of adjusted differences.
    e = f.y - f.z @ theta
    weights = {}
    delta = {}
    for key,idx in f.mixed.items():
        one = idx[f.x[idx]==1]
        zero = idx[f.x[idx]==0]
        weights[key] = len(one)*len(zero)/len(idx)
        delta[key] = float(e[one].mean()-e[zero].mean())
    return weights, delta


def average(weights, delta):
    return sum(w*delta[k] for k,w in weights.items())/sum(weights.values())


def decompose(full, clean):
    wf, df = contributions(full,full.theta)
    wr, dr = contributions(clean,clean.theta)
    _, dr_fixed = contributions(clean, full.theta)
    support = {k:wf[k] for k in wr}
    values = [
        ("all",average(wf,df)),
        ("clean_support",average(support,df)),
        ("clean_weights",average(wr,df)),
        ("clean_rows",average(wr,dr_fixed)),
        ("refit",average(wr,dr))
    ]
    assert abs(values[0][1]-full.beta)<1e-10
    assert abs(values[-1][1]-clean.beta)<1e-10
    session_rows = []
    for k in wf:
        session_rows.append(dict(session=k, date=full.rows[full.mixed[k][0]]["date"],
                                 full_n=len(full.mixed[k]), full_no=int(full.x[full.mixed[k]].sum()),
                                 full_weight=wf[k]/sum(wf.values()), full_difference=df[k],
                                 survives=int(k in wr), clean_n=len(clean.sessions.get(k,[])),
                                 clean_no=int(clean.x[clean.sessions[k]].sum()) if k in clean.sessions else 0,
                                 clean_weight=wr.get(k,0)/sum(wr.values()),
                                 clean_fixed_difference=dr_fixed.get(k),clean_difference=dr.get(k)))
    write_csv("session_components.csv",session_rows)
    out = []
    previous = values[0][1]
    for name,value in values:
        out.append(dict(step=name,beta=value,pct=pct(value),change_100beta=100*(value-previous)))
        previous = value
    assert abs(sum(r["change_100beta"] for r in out)-100*(clean.beta-full.beta)) < 1e-9
    write_csv("decomposition.csv",out)
    return out


def draw_indices(rows, clean_rows, draws):
    # Counts in all strata are invariant; only membership within a stratum changes.
    rng = np.random.default_rng(1132027)
    groups = defaultdict(list)
    clean_ids = {(r["a"],r["b"]) for r in clean_rows}
    for i,r in enumerate(rows):
        b = sum(r["gap"] > cutoff for cutoff in [1,2,4,8])
        groups[r["session"],r["old"],b].append(i)
    cell_log, parts = [],[]
    fixed = 0
    for (session,x,b),ix in sorted(groups.items()):
        n = len(ix)
        k = sum((rows[i]["a"], rows[i]["b"]) in clean_ids for i in ix)
        cell_log.append(dict(session=session,old=x,gap_class=b,available=n,kept=k,fixed=int(k in (0,n))))
        if not k:
            continue
        if n == k:
            parts.append(np.tile(ix,(draws,1)))
            fixed += n
        else:
            u = rng.random((draws,n))
            selected = np.argpartition(u,k-1,axis=1)[:,:k]
            parts.append(np.array(ix)[selected])
    write_csv("composition_cells.csv",cell_log)
    indices = np.column_stack(parts)
    assert indices.shape == (draws,len(clean_rows))
    return indices, fixed, sum(not c["fixed"] for c in cell_log)


def thin(full, clean, draws=4999):
    idx, fixed, variable_cells = draw_indices(full.rows, clean.rows, draws)
    all_data = np.column_stack([full.x,covariates(full.rows,"old"),full.y])
    # Session counts are constant across draws. Remove each session mean before least squares.
    ids = full.id[idx[0]]
    assert (full.id[idx] == ids[None,:]).all()
    sessions = [np.flatnonzero(ids == v) for v in np.unique(ids)]
    beta = []
    for block in np.array_split(idx,32):
        m = all_data[block]
        for j in sessions:
            m[:,j,:] -= m[:,j,:].mean(axis=1,keepdims=True)
        for q in m:
            x,z,y = q[:,0], q[:,1:-1], q[:,-1]
            rx = x - z @ np.linalg.lstsq(z,x,rcond=None)[0]
            beta.append(float(rx@y/(rx@rx)) if rx@rx >= 1e-10 else np.nan)
    beta = np.array(beta)
    # Validate selected random draws against the full dummy-variable model.
    for j in (0,1,draws//2,draws-1):
        m = Fit([full.rows[i] for i in idx[j]],"old","old")
        assert abs(m.beta-beta[j]) < 1e-8
    good = beta[np.isfinite(beta)]
    ge = int(sum(good >= clean.beta-1e-12))
    q = np.quantile(good,[.025,.5,.975])
    return dict(draws=draws, invalid=draws-len(good), fixed_rows=fixed, variable_cells=variable_cells,
                ge=ge, proportion=ge/len(good), q_beta=q.tolist(), q_pct=[pct(v) for v in q])


def audit(rows):
    panels = {
        "all":rows,
        "exclude_A":[r for r in rows if not r["ov_a"]],
        "exclude_B":[r for r in rows if not r["ov_b"]],
        "exclude_both":[r for r in rows if not r["ov_a"] and not r["ov_b"]]
    }
    models, table, cells = {},[],[]
    for key,sample in panels.items():
        f = Fit(sample,"old","old")
        models[key] = f
        table.append(dict(panel=key, **f.brief(), **interval(f,f.leave("date","old","old"))))
    write_csv("old_models.csv",table)
    for a,b in [(0,0),(1,0),(0,1),(1,1)]:
        sample = [r for r in rows if r["ov_a"]==a and r["ov_b"]==b]
        for group in group_summary(sample,"old"):
            group.pop("later_marks")
            cells.append(dict(ov_a=a,ov_b=b,**group))
    write_csv("overlap_cells.csv",cells)
    full, a, b, clean = list(models.values())
    assert abs(full.beta - (-.010302781619493148)) < 1e-8
    assert abs(clean.beta - .02112186320562974) < 1e-8
    paths = dict(remove_a_100beta=50*((a.beta-full.beta)+(clean.beta-b.beta)),
                 remove_b_100beta=50*((b.beta-full.beta)+(clean.beta-a.beta)))
    return dict(paths=paths,steps=decompose(full,clean),thinning=thin(full,clean))
