"""T-3105. Input checks and source schema adapted from @hey-dmitri / T-2874."""
import argparse
import collections as C
import csv
import datetime as D
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
import numpy as np

SEASONS=(2022,2023,2024)
HASH={
'2022-bouts.csv':'878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4',
'2022-listeners.csv':'01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4',
'2022-recordings.csv':'22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0',
'2023-bouts.csv':'173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b',
'2023-listeners.csv':'43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919',
'2023-recordings.csv':'fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d',
'2024-bouts.csv':'65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31',
'2024-listeners.csv':'9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40',
'2024-recordings.csv':'62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9'}
FEATURES=("recent","earlier","recent_log_count","earlier_log_count","last_active",
          "prior_fraction","n_other","other_recent","angular_sep","log_duration",
          "snr","low","recording_seconds","cutoff_fraction","tod_sin","tod_cos","doy_sin","doy_cos")
CUES=("gap","scatter","log_click_count")


def checked_rows(folder,name):
    data = (
        subprocess.check_output(
            ["git", "show", f"af56e2bf0:experiments/slow-listeners/{name}"]
        )
        if folder == "git"
        else (Path(folder) / name).read_bytes()
    )
    if hashlib.sha256(data).hexdigest()!=HASH[name]:
        raise ValueError("hash differs: "+name)
    return list(csv.DictReader(data.decode().splitlines()))


def stamp(name):
    return D.datetime.strptime(re.search(r'\d{8}T\d{6}',name).group(),'%Y%m%dT%H%M%S').replace(tzinfo=D.timezone.utc)


def week(t):
    return int(t.timestamp()//60)//10080


def activity(s):
    return sum(c>=2 for c in s)/len(s)


def angle(a,b):
    return abs((a-b+180)%360-180)


def load(folder):
    r,b,l={},C.defaultdict(list),C.defaultdict(list)
    counts={s:C.Counter() for s in SEASONS}
    for s in SEASONS:
        for x in checked_rows(folder,f"{s}-recordings.csv"):
            name=x['recording']
            assert name not in r
            t=stamp(name); sec=int(x['seconds'])
            assert sec>0
            r[name]=(s,sec,t,week(t))
            counts[s]['recordings']+=1
        for j,x in enumerate(checked_rows(folder,f"{s}-bouts.csv")):
            name=x['recording']; assert r[name][0]==s
            counts[s]['bouts']+=1
            try:
                v={k:float(x[k]) for k in ('begin','end','clicks','gap','scatter','bearing','snr','low')}
                valid=(all(math.isfinite(a) for a in v.values()) and
                       0<=v['begin']<v['end']<=r[name][1] and
                       v['clicks']>0 and v['gap']>0 and v['scatter']>=0)
            except (ValueError,TypeError):
                valid=False; v={}
            if not valid:
                counts[s]['invalid_bout_rows']+=1
            b[name].append((j,v if valid else None))
        for j,x in enumerate(checked_rows(folder,f"{s}-listeners.csv")):
            name=x['recording']; assert r[name][0]==s
            if x['who']!='listener':
                counts[s]['nonlistener_rows']+=1
                continue
            counts[s]['listener_rows']+=1
            try:
                a=float(x['bearing'])
                n=[int(c,36) for c in x['clicks_in_5s']]
                p=[int(c) for c in x['pace_in_10s_ms'].split()]
                if not (math.isfinite(a) and all(c>=0 for c in p)
                        and len(n)>=r[name][1]//5 and len(p)>=r[name][1]//10):
                    raise ValueError
                l[name].append((j,a,n,p))
            except (ValueError,TypeError):
                counts[s]['invalid_listener_rows']+=1
    return r,b,l,counts



def switches(bits):
    return sum(left != right for left, right in zip(bits, bits[1:]))


def endpoint(n, i):
    bits = tuple(c >= 2 for c in n[i:i+6])
    k = sum(bits)
    return bits, k, int(3 * switches(bits) < k * (6 - k))


def supported(rows, i):
    return [
        (ident, sep, n, p)
        for ident, sep, n, p in rows
        if sum(n[:i]) >= 30 and sum(q > 0 for q in p[:(5*i)//10]) >= 2
    ]


def overlaps(bouts, excluded_id, start, end):
    return any(
        j != excluded_id and b["begin"] < end and b["end"] > start
        for j, b in bouts
    )


def predictors(rows, i, sec, t, bout, duration):
    recent = {ident: activity(n[i-6:i]) for ident, _, n, _ in rows}
    tod = (t.hour*3600 + t.minute*60 + t.second) * 2*math.pi/86400
    doy = (t.timetuple().tm_yday-1) * 2*math.pi/365.25
    for ident, sep, n, p in rows:
        other = [a for j, a in recent.items() if j != ident]
        bits = [c >= 2 for c in n[i-12:i]]
        run = 1
        for bit in reversed(bits[:-1]):
            if bit != bits[-1]:
                break
            run += 1
        pace_end = (5*i)//10
        pace = [q for q in p[max(0, pace_end-6):pace_end] if q > 0]
        x = [
            recent[ident], activity(n[i-12:i-6]), math.log1p(sum(n[i-6:i])),
            math.log1p(sum(n[i-12:i-6])), bits[-1], activity(n[:i]),
            len(other), sum(other)/len(other) if other else 0, sep,
            math.log1p(duration), bout["snr"], bout["low"], sec, 5*i/sec,
            math.sin(tod), math.cos(tod), math.sin(doy), math.cos(doy),
            *bits, switches(bits[:6]), switches(bits[6:]), run,
            math.log1p(sum(pace)/len(pace)) if pace else 0, len(pace),
        ]
        yield ident, i, x, endpoint(n, i)


def cases(folder, mutate=None):
    rec, bouts, listeners, census = load(folder)
    week_seasons = C.defaultdict(set)
    for season, _, _, w in rec.values():
        week_seasons[w].add(season)
    excluded = sorted(w for w, seasons in week_seasons.items() if len(seasons) > 1)
    post, lead = [], []
    for name, (season, sec, t, w) in sorted(rec.items(), key=lambda item: (item[1][0], item[0])):
        co = census[season]
        if w in excluded:
            co["cross_season_week_recordings"] += 1
            continue
        marked = bouts[name]
        if not marked:
            continue
        co["bout_recordings"] += 1
        if any(b is None for _, b in marked):
            co["invalid_bout_recordings"] += 1
            continue
        opportunities = []
        for j, b in marked:
            i = math.floor((b["end"]+20)/5)+1
            if i < 12 or 5*(i+6) > sec:
                co["timing_rejected_bouts"] += 1
            elif any(q != j and u["begin"] < 5*i and u["end"] >= b["begin"] for q, u in marked):
                co["overlap_rejected_bouts"] += 1
            else:
                co["timing_eligible_bouts"] += 1
                opportunities.append((i, b["end"], b["begin"], j, b))
        for i, _, _, j, b in sorted(opportunities):
            co["attempted_bouts"] += 1
            directional = []
            for ident, bearing, n, p in listeners[name]:
                co["attempted_listener_rows"] += 1
                sep = angle(bearing, b["bearing"])
                if sep <= 15:
                    co["bearing_rejected"] += 1
                    continue
                if mutate and name in mutate:
                    cutoff = mutate[name]
                    n = n[:cutoff] + [0 if c >= 2 else 3 for c in n[cutoff:]]
                    pcut = (5*cutoff)//10
                    p = p[:pcut] + [0 if q else 800 for q in p[pcut:]]
                directional.append((ident, sep, n, p))
            eligible = supported(directional, i)
            co["prior_support_rejected"] += len(directional) - len(eligible)
            if not eligible:
                co["no_supported_listener_bouts"] += 1
                continue
            co["selected_recordings"] += 1
            co["cases"] += len(eligible)
            dur = b["end"]-b["begin"]
            meta = dict(
                season=season, name=name, week=w, month=t.strftime("%Y-%m"),
                duration=dur, durbin=sum(dur >= edge for edge in (30,60,120)),
                cue=[b["gap"], b["scatter"], math.log1p(b["clicks"])],
                clear=b["clicks"] >= 7 and b["scatter"] < .05,
                quiet=not overlaps(marked, j, 5*i, 5*(i+6)),
            )
            for ident, cutoff, x, target in predictors(eligible, i, sec, t, b, dur):
                post.append(dict(meta, id=(season, j, ident), i=cutoff, x=x, target=target))
            li = math.floor(b["begin"]/5)-6
            if li >= 12 and not overlaps(marked, None, 5*li, 5*(li+6)):
                for ident, cutoff, x, target in predictors(supported(eligible, li), li, sec, t, b, dur):
                    lead.append(dict(meta, id=(season, j, ident), i=cutoff, x=x, target=target))
            break
    return post, lead, census, excluded


def rank(values):
    unique, inverse, counts = np.unique(values, return_inverse=True, return_counts=True)
    del unique
    return (np.cumsum(counts) - (counts+1)/2)[inverse]


def results_profile(rows):
    out = {}
    for season in SEASONS:
        group = [r for r in rows if r["season"] == season]
        k = [r["target"][1] for r in group]
        cue = np.array([r["cue"] for r in group]).reshape(-1, 3)
        out[season] = dict(
            recordings=len({r["name"] for r in group}),
            cases=len(group), counts=np.bincount(k, minlength=7).tolist() if k else [0]*7,
            weeks=len({r["week"] for r in group}),
            scored_weeks=len({r["week"] for r in group if 0 < r["target"][1] < 6}),
            cue_vs_k_spearman=[
                float(np.corrcoef(rank(c), rank(k))[0,1])
                if len(set(k)) > 1 and len(set(c)) > 1 else None
                for c in cue.T
            ],
        )
    return out


def weights(week):
    counts = C.Counter(week)
    return np.array([len(week)/(len(counts)*counts[w]) for w in week])


def fit_vectors(x, k, y, tr, weeks, extra=None):
    """Output five probabilities per row and per target column. Only train k indexes features."""
    if extra is not None:
        x = np.column_stack((x, extra))
    indicator = np.eye(5)
    train = np.column_stack((x[tr], indicator[k[tr]-1]))
    w = weights(weeks[tr])
    mean = np.average(train, axis=0, weights=w)
    sd = np.sqrt(np.average((train-mean)**2, axis=0, weights=w))
    use = sd > 1e-12
    z = (train[:,use]-mean[use])/sd[use]
    center = np.average(y[tr], axis=0, weights=w)
    coef = np.linalg.solve(z.T @ (w[:,None]*z) + np.eye(z.shape[1]), z.T @ (w[:,None]*(y[tr]-center)))
    all_count = np.concatenate((
        np.repeat(x[:,None,:], 5, axis=1), np.broadcast_to(indicator, (len(x),5,5))
    ), axis=2)
    return np.clip(((all_count[:,:,use]-mean[use])/sd[use]) @ coef + center, 0, 1)


def support(k, y, tr, te, weeks, season):
    observed = dict(
        train=len(tr), test=len(te), train_weeks=len(set(weeks[tr])),
        test_weeks=len(set(weeks[te])),
        test_season_weeks=[len(set(weeks[te][season[te] == s])) for s in (2022,2024)],
        train_k=np.bincount(k[tr], minlength=6)[1:].tolist(),
        test_k=np.bincount(k[te], minlength=6)[1:].tolist(),
        train_classes=np.bincount(y[tr], minlength=2).tolist(),
        test_classes=np.bincount(y[te], minlength=2).tolist(),
    )
    passed = (min(observed["train"], observed["test"]) >= 80
              and min(observed["train_weeks"], observed["test_weeks"]) >= 12
              and min(observed["test_season_weeks"]) >= 5
              and min(observed["train_k"] + observed["test_k"]) >= 5
              and min(observed["train_classes"] + observed["test_classes"]) >= 15)
    return observed, passed


def week_loss(loss, week):
    return {int(w): float(np.mean(loss[week == w])) for w in np.unique(week)}


def grouped_losses(loss, weeks):
    if len(weeks) == 0:
        return None
    return [float(np.mean(list(week_loss(v, weeks).values()))) for v in loss.T]


def score_rows(rows, casefile=None):
    """Main, lead and lead-matched forecast. Fitting uses informative training labels."""
    n = len(rows)
    season = np.array([r["season"] for r in rows])
    weeks = np.array([r["week"] for r in rows])
    name = np.array([r["name"] for r in rows])
    x = np.array([r["x"] for r in rows])
    cue = np.array([r["cue"] for r in rows])
    k = np.array([r["target"][1] for r in rows], int)
    y = np.array([r["target"][2] for r in rows], int)
    tr = np.flatnonzero((season == 2023) & (k > 0) & (k < 6))
    te = np.flatnonzero((season != 2023) & (k > 0) & (k < 6))
    coverage, passed = support(k, y, tr, te, weeks, season)
    report = {"profile": results_profile(rows), "support": coverage, "coverage_pass": passed}
    if not len(tr) or not len(te):
        return report, None

    def predict(labels, donor=None):
        vectors = fit_vectors(x, k, labels, tr, weeks, None if donor is None else cue[donor])
        return vectors, vectors[te, k[te]-1]

    v0, p0 = predict(y[:,None])
    v1, p1 = predict(y[:,None], np.arange(n))
    loss = (np.column_stack((p0,p1))-y[te,None])**2
    report.update(
        errors=grouped_losses(loss, weeks[te]), case_errors=loss.mean(axis=0).tolist(),
        season_errors={int(s): grouped_losses(loss[season[te] == s], weeks[te][season[te] == s])
                       for s in (2022,2024)},
        k_errors={j: grouped_losses(loss[k[te] == j], weeks[te][k[te] == j]) for j in range(1,6)},
    )
    for field in ("clear", "quiet"):
        mask = np.array([rows[t][field] for t in te])
        report[field] = dict(cases=int(mask.sum()), errors=grouped_losses(loss[mask], weeks[te][mask]))
    diff = loss[:,0]-loss[:,1]
    wd = week_loss(diff, weeks[te])
    u = np.unique(weeks[te])
    boot = np.random.default_rng(79001).integers(len(u), size=(2000,len(u)))
    gain = float(np.mean(list(wd.values())))
    report["gain"] = gain
    report["week_gains"] = wd
    report["ci"] = np.sort(np.array(list(wd.values()))[boot].mean(axis=1))[[50,1949]].tolist()
    heavy = max(u, key=lambda w: (np.count_nonzero(weeks[te] == w), w))
    without = [np.mean([d for q,d in wd.items() if q != w]) for w in u] if len(u) > 1 else []
    report["largest_week"] = [int(heavy), int(np.count_nonzero(weeks[te] == heavy)), without[list(u).index(heavy)] if without else None]
    report["leave_week_range"] = [min(without),max(without)] if without else None
    report["test_outcomes"] = dict(help=int(sum(diff > 1e-12)), worse=int(sum(diff < -1e-12)), tie=int(sum(abs(diff) <= 1e-12)))
    if casefile:
        with Path(casefile).open("w", encoding="utf-8") as f:
            for i, r in enumerate(rows):
                f.write(json.dumps(dict(recording=r["name"], id=r["id"], cutoff=5*r["i"],
                                        target=r["target"], baseline=v0[i,:,0].tolist(),
                                        cue_model=v1[i,:,0].tolist())) + "\n")
    return report, (season, weeks, name, x, cue, k, y, tr, te, boot, predict, v0, v1)


def placebo_maps(rows, name, tr, te):
    strata = C.defaultdict(set)
    first = {}
    for j, r in enumerate(rows):
        strata[r["season"], r["month"], r["durbin"]].add(r["name"])
        first.setdefault(r["name"], j)
    groups = [[first[n] for n in sorted(v)] for _, v in sorted(strata.items())]
    movable = {name[i] for group in groups if len(group) > 1 for i in group}
    share = [len(movable & set(name[idx]))/len(set(name[idx])) if len(idx) else 0 for idx in (tr,te)]
    lookup = np.array([first[n] for n in name])
    generator = np.random.default_rng(79002)
    maps = []
    for _ in range(99):
        mapping = np.arange(len(rows))
        for g in groups:
            mapping[g] = generator.permutation(g)
        maps.append(mapping[lookup])
    return share, maps, sorted(set(lookup[np.r_[tr,te]]))


def wilson(count, n):
    z = 1.959963984540054
    p = count/n
    width = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return [(p+z*z/(2*n)+d*width)/(1+z*z/n) for d in (-1,1)]


def placebo_and_plant(report, rows, model):
    season, week, name, _, cue, k, y, tr, te, boot, predict, frozen0, frozen1 = model
    coverage, donors, informative_files = placebo_maps(rows, name, tr, te)
    report["placebo_coverage"] = coverage
    dur = np.array([r["duration"] for r in rows])
    ix = np.array(informative_files)
    moves = np.array([mapping[ix] for mapping in donors])
    ratios = abs(np.log(dur[moves]/dur[ix]))
    changed = ratios[moves != ix]
    report["placebo_duration"] = [float(v) for v in np.quantile(changed, [.5,.95])] if len(changed) else None

    v = np.unique(week[te])
    w = v[:,None] == week[te]
    weekly = w/w.sum(axis=1, keepdims=True)
    season_masks = [np.array([week[i] for i in te if season[i] == s]) for s in (2022,2024)]
    masks = [np.isin(v, s) for s in season_masks]
    heavy_mask = v != report["largest_week"][0]

    rng = np.random.default_rng(79003)
    weeks = np.unique(week)
    names = np.unique(name)
    week_noise = rng.normal(0, .05, (len(weeks),50))[np.searchsorted(weeks, week)]
    rec_noise = rng.normal(0, .10, (len(names),50))[np.searchsorted(names, name)]
    uniforms = rng.random((len(rows),50))
    historical_z = np.clip((cue[:,0]-cue[tr,0].mean())/cue[tr,0].std(),-2,2) if cue[tr,0].std() > 1e-12 else np.zeros(len(rows))
    probabilities = frozen0[np.arange(len(rows)), np.clip(k-1,0,4),0]
    artificial = [
        uniforms < np.clip(probabilities[:,None] + week_noise + rec_noise + delta*historical_z[:,None],.02,.98)
        for delta in (0,.10,.20)
    ]
    labels = np.column_stack((y,*artificial)).astype(float)
    _, f0 = predict(labels)
    _, f1 = predict(labels, np.arange(len(rows)))
    loss0 = (f0-labels[te])**2
    real_w = weekly @ (loss0-(f1-labels[te])**2)
    simulated_placebo = [
        (weekly @ (loss0-(predict(labels, m)[1]-labels[te])**2)).mean(axis=0)
        for m in donors
    ]
    simulated_placebo = np.array(simulated_placebo)
    cutoff = np.sort(simulated_placebo,axis=0)[94]
    boot_low = np.sort(real_w[boot].mean(axis=1),axis=0)[50]
    gain = real_w.mean(axis=0)
    season_gains = [real_w[m].mean(axis=0) if m.any() else np.full(len(gain), np.nan) for m in masks]
    heavy_gains = real_w[heavy_mask].mean(axis=0) if heavy_mask.any() else np.full(len(gain), np.nan)
    gate = ((gain >= .01) & (boot_low > 0) & (season_gains[0] > 0) & (season_gains[1] > 0)
            & (heavy_gains > 0) & (gain > cutoff) & (min(coverage) >= .50))
    gate &= [support(k, a.astype(int), tr, te, week, season)[1] for a in labels.T]
    np.testing.assert_allclose(f1[:,0], frozen1[te,k[te]-1,0], atol=1e-12)
    np.testing.assert_allclose(gain[0], report["gain"], atol=1e-12)
    report["placebo_gains"] = simulated_placebo[:,0].tolist()
    report["placebo_cutoff"] = float(cutoff[0])
    report["placebos_at_least_observed"] = int(sum(simulated_placebo[:,0] >= gain[0]))
    report["plant"] = []
    for delta, call in zip((0,.10,.20), np.split(gate[1:],3)):
        count = int(sum(call))
        report["plant"].append(dict(delta=delta, passes=count, draws=50, interval=wilson(count,50)))
    return bool(gate[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Directory of nine immutable CSVs, or git for pinned blobs")
    parser.add_argument("--cases", help="Optional private JSONL path for the full opportunity list")
    args = parser.parse_args()
    post, lead, census, excluded = cases(args.input)
    result, model = score_rows(post, args.cases)
    lead_result, lead_model = score_rows(lead)
    ids = {r["id"] for r in lead}
    matched, matched_model = score_rows([r for r in post if r["id"] in ids])
    for cohort, cohort_rows, cohort_model in (
        (lead_result, lead, lead_model), (matched, [r for r in post if r["id"] in ids], matched_model)
    ):
        if cohort_model:
            cohort["placebo_coverage"] = placebo_maps(
                cohort_rows, cohort_model[2], cohort_model[7], cohort_model[8]
            )[0]
            cohort["coverage_pass"] &= min(cohort["placebo_coverage"]) >= .50
    lead_blocks = (lead_result["coverage_pass"] and matched["coverage_pass"]
                  and lead_result["gain"] > 0 and lead_result["gain"] >= matched["gain"])
    positive = placebo_and_plant(result, post, model) if model else False
    mutated, _, _, _ = cases(args.input, {r["name"]: r["i"] for r in post})
    def inputs(rows):
        return [(r["id"],r["i"],r["x"],r["cue"]) for r in rows]
    assert inputs(post) == inputs(mutated)
    assert all(a["target"][0] != b["target"][0] for a,b in zip(post,mutated))
    if model:
        season, weeks, _, _, _, k, y, tr, _, _, _, v0, v1 = model
        del season
        for use_cue, frozen in ((False,v0),(True,v1)):
            change_vectors = fit_vectors(
                np.array([r["x"] for r in mutated]), k, y[:,None], tr, weeks,
                np.array([r["cue"] for r in mutated]) if use_cue else None,
            )
            np.testing.assert_array_equal(frozen, change_vectors)
    result.update(census=census, excluded_weeks=excluded, lead=lead_result, matched=matched,
                  lead_blocks=lead_blocks, positive=bool(positive and not lead_blocks),
                  cutoff_guard=dict(rows=len(post), patterns_changed=len(post),
                                    counts_changed=sum(a["target"][1] != b["target"][1] for a,b in zip(post,mutated)),
                                    forecasts_changed=0))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
