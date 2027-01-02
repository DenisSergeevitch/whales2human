//! Click or echo, and which reflection.
use crate::{count::{self, Row, Settings}, model, signal};

#[derive(Clone, Copy, Debug)]
pub struct Judge { pub from: f64, pub upto: f64, pub tol: f64, pub hits: usize, pub times: f64, pub sure: f64, pub louder: f64, pub piece: f64, pub share: f64, pub free: bool }
impl Default for Judge {
    /// `from`..`upto` delays judged, s; `tol` distance from the line, s; at least `hits` on a line and `times` luck; `sure` least P for a verdict; an echo may be `louder` dB over its click; lines are straight over `piece` s and hold at least `share` of the row
    fn default() -> Self { Judge { from: 0.03, upto: 1.2, tol: 0.004, hits: 6, times: 1.7, sure: 0.5, louder: 0.0, piece: 30.0, share: 0.3, free: false } }
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Kind { Click, Echo, Loose }
#[derive(Clone, Copy, Debug)]
pub struct Verdict { pub kind: Kind, pub p: f64, pub of: usize, pub delay: f64 }

/// Best straight line of delays between `src` and the clicks after them (`side` 1) or before them (-1): (pairs (first, echo), delay at the middle, drift)
fn search(t: &[f64], a: &[f64], src: &[(f64, usize)], cand: &[usize], side: f64, j: &Judge) -> (Vec<(usize, usize)>, f64, f64) {
    let mid = 0.5 * (src[0].0 + src[src.len() - 1].0);
    let mut d: Vec<(f64, f64, usize, usize)> = vec![];
    for &(ts, s) in src {
        let (lo, hi) = if side > 0.0 { (ts + j.from, ts + j.upto) } else { (ts - j.upto, ts - j.from) };
        for &i in &cand[cand.partition_point(|&i| t[i] < lo)..] {
            if t[i] > hi { break; }
            let (f, e) = if side > 0.0 { (s, i) } else { (i, s) };
            if a[e] <= a[f] + j.louder { d.push((ts - mid, (t[i] - ts) * side, f, e)); }
        }
    }
    let (mut b, mut r) = ((0usize, 0.0, 0.0), vec![]);
    for q in -50..=50 {
        let sl = q as f64 * 6e-5;
        r.clear();
        r.extend(d.iter().map(|&(u, w, ..)| w - sl * u));
        r.sort_by(|x: &f64, y| x.total_cmp(y));
        let mut i = 0;
        for k in 0..r.len() { while r[k] - r[i] > 2.0 * j.tol { i += 1; } if k + 1 - i > b.0 { b = (k + 1 - i, 0.5 * (r[k] + r[i]), sl); } }
    }
    let mut v: Vec<(usize, usize)> = d.iter().filter(|&&(u, w, ..)| (w - b.2 * u - b.1).abs() <= j.tol).map(|v| (v.2, v.3)).collect();
    v.sort_by_key(|q| if side > 0.0 { q.1 } else { q.0 });
    v.dedup_by_key(|q| if side > 0.0 { q.1 } else { q.0 });
    (v, b.1, b.2)
}
/// The line, if it beats luck: the same search with every source click moved by up to 60 ms, eight times.
fn line(t: &[f64], a: &[f64], src: &[usize], cand: &[usize], side: f64, j: &Judge) -> Option<(Vec<(usize, usize)>, f64)> {
    if src.len() < 5 { return None; }
    let own: Vec<(f64, usize)> = src.iter().map(|&i| (t[i], i)).collect();
    let (hit, ..) = search(t, a, &own, cand, side, j);
    if hit.len() < j.hits || (hit.len() as f64) < j.share * src.len() as f64 { return None; }
    let mut s = 0x2545F4914F6CDD1Du64 ^ src[0] as u64;
    let mut luck = 0.0;
    for _ in 0..8 {
        let mut m: Vec<(f64, usize)> = own.iter().map(|&(x, i)| { s ^= s << 13; s ^= s >> 7; s ^= s << 17; (x + ((s >> 11) as f64 / (1u64 << 53) as f64 - 0.5) * 0.12, i) }).collect();
        m.sort_by(|x, y| x.0.total_cmp(&y.0));
        luck += search(t, a, &m, cand, side, j).0.len() as f64 / 8.0;
    }
    if (hit.len() as f64) < j.times * luck { return None; }
    let q = 1.0 - luck / hit.len() as f64;
    Some((hit, q))
}

/// A verdict for every click, with the rows it is based on.
pub fn judge(t: &[f64], a: &[f64], s: &Settings, j: &Judge) -> (Vec<Verdict>, Vec<Row>) {
    let rows = count::rows(t, a, s);
    let n = t.len();
    let mut v = vec![Verdict { kind: Kind::Loose, p: 0.0, of: usize::MAX, delay: 0.0 }; n];
    for r in &rows { for &i in &r.idx { v[i].kind = Kind::Click; v[i].p = 1.0; } }
    let mut e: Vec<(f64, usize, f64)> = vec![(0.0, usize::MAX, 0.0); n]; // P(echo), of, delay
    let mut first = vec![0.0f64; n]; // P(first arrival with an echo behind it)
    for r in &rows {
        let (x, y) = (t[r.idx[0]], t[*r.idx.last().unwrap()]);
        let k = ((y - x) / j.piece).round().max(1.0) as usize;
        let own: std::collections::HashSet<usize> = r.idx.iter().copied().collect();
        for p in 0..k {
            let (lo, hi) = (x + (y - x) * p as f64 / k as f64, x + (y - x) * (p + 1) as f64 / k as f64 + 1e-9);
            let src: Vec<usize> = r.idx.iter().copied().filter(|&i| t[i] >= lo && t[i] <= hi).collect();
            let mut cand: Vec<usize> = (0..n).filter(|i| !own.contains(i) && t[*i] >= lo - j.upto && t[*i] <= hi + j.upto).collect();
            for side in [-1.0, 1.0] {
                for _ in 0..3 {
                    let Some((hit, q)) = line(t, a, &src, &cand, side, j) else { break };
                    for &(o, i) in &hit { if q > e[i].0 { e[i] = (q, o, t[i] - t[o]); } first[o] = first[o].max(q); }
                    let g: std::collections::HashSet<usize> = hit.iter().map(|h| if side > 0.0 { h.1 } else { h.0 }).collect();
                    cand.retain(|i| !g.contains(i));
                }
            }
        }
    }
    if j.free {
        let end = t.last().copied().unwrap_or(0.0);
        let k = (end / j.piece).ceil().max(1.0) as usize;
        for p in 0..k {
            let (lo, hi) = (p as f64 * j.piece, (p + 1) as f64 * j.piece);
            let src: Vec<usize> = (0..n).filter(|&i| t[i] >= lo && t[i] < hi && e[i].0 < j.sure).collect();
            let mut cand: Vec<usize> = (0..n).filter(|&i| t[i] >= lo && t[i] <= hi + j.upto && e[i].0 < j.sure).collect();
            for _ in 0..4 {
                let few = Judge { share: 0.0, hits: 8, ..*j };
                let Some((hit, q)) = line(t, a, &src, &cand, 1.0, &few) else { break };
                for &(o, i) in &hit { if q > e[i].0 { e[i] = (q, o, t[i] - t[o]); } first[o] = first[o].max(q); }
                let g: std::collections::HashSet<usize> = hit.iter().map(|h| h.1).collect();
                cand.retain(|i| !g.contains(i));
            }
        }
    }
    for i in 0..n {
        let (q, o, d) = e[i];
        if q >= j.sure { v[i] = Verdict { kind: Kind::Echo, p: q, of: o, delay: d }; }
        else if first[i] >= j.sure { v[i].kind = Kind::Click; v[i].p = first[i]; }
        else if v[i].kind == Kind::Click { v[i].p = 1.0 - q; if v[i].p < 0.5 { v[i].kind = Kind::Loose; } }
    }
    (v, rows)
}
/// Gaps of a row that vary this little (share of the gap) are a machine, not a whale.
pub fn machine(t: &[f64], r: &Row) -> bool {
    let g: Vec<f64> = r.idx.windows(2).map(|w| t[w[1]] - t[w[0]]).collect();
    let m = signal::median(&mut g.clone());
    let near: Vec<f64> = g.iter().filter(|v| (*v / m - 1.0).abs() < 0.3).map(|v| (v / m - 1.0).abs()).collect();
    near.len() >= 7 && signal::median(&mut near.clone()) < 0.003
}

#[derive(Clone, Debug)]
pub struct Line { pub strength: f64, pub delay: f64, pub drift: f64 }
/// Echo lines in the sound behind the clicks `at` (all of `known` blanked). `side` -1 looks BEFORE the clicks: no echo can be there, so that is the control.
pub fn lines(l: &[f64], ms: f64, at: &[f64], known: &[f64], side: f64, from: f64, upto: f64, most: usize) -> Vec<Line> {
    // l: level per ms (dB), ms: time of l[0]
    let mut v: Vec<f64> = l.iter().map(|x| x.clamp(0.0, 12.0)).collect();
    for &k in known { let i = ((k - ms) * 1e3) as isize; for q in (i - 6).max(0)..(i + 15).min(v.len() as isize) { v[q as usize] = f64::NAN; } }
    let mid = at.iter().sum::<f64>() / at.len().max(1) as f64;
    let (a, b) = ((from * 1e3) as usize, (upto * 1e3) as usize);
    let mut best: Vec<(f64, f64)> = vec![(0.0, 0.0); b - a];
    for q in -12..=12 {
        let sl = q as f64 * 0.1;
        let mut c: Vec<f64> = (a..b).map(|d| {
            let (mut s, mut n) = (0.0, 0);
            for &t in at {
                let i = ((t - ms) * 1e3 + side * (d as f64 + sl * (t - mid))).round();
                if i >= 0.0 && (i as usize) < v.len() && !v[i as usize].is_nan() { s += v[i as usize]; n += 1; }
            }
            if (n as f64) < 0.4 * at.len() as f64 { f64::NAN } else { s / n as f64 }
        }).collect();
        let m = signal::median(&mut c.iter().copied().filter(|x| !x.is_nan()).collect::<Vec<_>>());
        for (k, x) in c.iter_mut().enumerate() { if !x.is_nan() && *x - m > best[k].0 { best[k] = (*x - m, sl); } }
    }
    let mut out = vec![];
    for _ in 0..most {
        let Some(k) = (0..best.len()).max_by(|&x, &y| best[x].0.total_cmp(&best[y].0)) else { break };
        if best[k].0 <= 0.0 { break; }
        out.push(Line { strength: best[k].0, delay: (a + k) as f64 / 1e3, drift: best[k].1 });
        for q in k.saturating_sub(40)..(k + 41).min(best.len()) { best[q].0 = 0.0; }
    }
    out
}
/// Level per millisecond.
pub fn per_ms(x: &[f32], fs: f64, lo: f64, hi: f64) -> Vec<f64> {
    let (_, l) = signal::level(x, fs, lo, hi);
    let k = fs / 1e3;
    (0..(l.len() as f64 / k) as usize).map(|i| l[(i as f64 * k) as usize..(((i + 1) as f64 * k) as usize).min(l.len())].iter().copied().fold(f64::MIN, f64::max)).collect()
}

#[derive(Clone, Debug)]
pub struct Paths { pub least_depth: f64, pub surface_possible: bool, pub earliest_seabed: f64, pub seabed_range: Option<(f64, f64)> }
/// What one delay (s) can be. `far`: how far a whale can be heard, m.
pub fn paths(d: f64, water: f64, h: f64, c: f64, far: f64) -> Paths {
    let f = |z: f64, r: f64| model::echoes(z, r, water, h, c).seabed_surface;
    let zs = || (0..=50).map(|i| 5.0 + (water - 10.0) * i as f64 / 50.0);
    let early = zs().map(|z| f(z, far)).fold(f64::MAX, f64::min);
    // range at which the seabed-then-surface path has this delay, for whales at every depth
    let mut rr: Vec<f64> = vec![];
    for z in zs() { let (mut a, mut b) = (0.0, far); if f(z, a) < d || f(z, b) > d { continue; } for _ in 0..50 { let m = 0.5 * (a + b); if f(z, m) > d { a = m } else { b = m } } rr.push(a); }
    let g = if rr.is_empty() { None } else { Some((rr.iter().copied().fold(f64::MAX, f64::min), rr.iter().copied().fold(0.0, f64::max))) };
    Paths { least_depth: d * c / 2.0, surface_possible: d <= model::longest_surface(water, h, c), earliest_seabed: early, seabed_range: g }
}
/// Depth and range where the line has delay `d` and the bounce under the microphone `b` (s). `late`: read the line as seabed-then-surface. Several answers are possible.
pub fn locate(d: f64, b: f64, water: f64, h: f64, c: f64, late: bool) -> Vec<(f64, f64)> {
    let m = water - h;
    let far = |k: f64, z: f64, x: f64| ((k * k - (m - z).powi(2)) - x * x) / (2.0 * x); // direct path length from one delay
    let g = |z: f64| far(2.0 * water - m - z, z, b * c) - far(if late { 2.0 * water - z + m } else { m + z }, z, d * c);
    let mut out = vec![];
    let zs: Vec<f64> = (0..=1700).map(|i| 1.0 + (water - 2.0) * i as f64 / 1700.0).collect();
    for w in zs.windows(2) {
        if g(w[0]).signum() == g(w[1]).signum() { continue; }
        let (mut a, mut e) = (w[0], w[1]);
        for _ in 0..50 { let q = 0.5 * (a + e); if g(q).signum() == g(a).signum() { a = q } else { e = q } }
        let l = far(2.0 * water - m - a, a, b * c);
        if l >= (m - a).abs() { out.push((a, (l * l - (m - a).powi(2)).sqrt())); }
    }
    out
}
