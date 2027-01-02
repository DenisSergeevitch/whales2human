//! The least number of whales clicking at once: rows of even clicks, with echoes of a row folded into it.
use crate::signal::median;

#[derive(Clone, Debug)]
pub struct Settings {
    pub gap: (f64, f64),     // seconds between clicks of one whale
    pub wander: f64,         // step-to-step change of the gap, natural log
    pub loud: f64,           // step-to-step change of level, dB
    pub lost: f64,           // cost of one click not heard
    pub score: f64,          // least score of a row
    pub least: usize,        // least clicks in a row
    pub echo: f64,           // longest echo delay, s
    pub tol: f64,            // how far an echo may sit from its smooth line, s
    pub copy: f64,           // share of a row that must sit on the line to call it an echo
}
impl Default for Settings {
    fn default() -> Self { Settings { gap: (0.45, 1.6), wander: 0.05, loud: 1.5, lost: 1.5, score: 6.5, least: 8, echo: 1.2, tol: 0.003, copy: 0.4 } }
}
#[derive(Clone, Debug)]
pub struct Row { pub idx: Vec<usize>, pub score: f64, pub family: usize, pub delay: f64 }

/// Best row by likelihood ratio: "next click where the pace says" against "clicks at random".
fn best(t: &[f64], a: &[f64], free: &[usize], s: &Settings) -> Option<Row> {
    let n = free.len();
    if n < s.least { return None; }
    let sd = { let m = median(&mut free.iter().map(|&i| a[i]).collect::<Vec<_>>()); (free.iter().map(|&i| (a[i] - m).powi(2)).sum::<f64>() / n as f64).sqrt().max(1.0) };
    // local rate, 10 s wide
    let rate: Vec<f64> = (0..n).map(|i| {
        let (lo, hi) = (t[free[i]] - 5.0, t[free[i]] + 5.0);
        let c = free.partition_point(|&j| t[j] < hi) - free.partition_point(|&j| t[j] < lo);
        (c as f64 / 10.0).max(0.3)
    }).collect();
    struct P { j: usize, i: usize, base: f64, v: f64, from: usize, len: usize }
    let mut p: Vec<P> = vec![];
    let mut start = vec![0usize; n + 1]; // pairs ending at j are p[start[j]..start[j+1]]
    let mut top = (f64::MIN, usize::MAX);
    for k in 0..n {
        start[k] = p.len();
        let tk = t[free[k]];
        for j in (0..k).rev() {
            let g = tk - t[free[j]];
            if g > 2.0 * s.gap.1 { break; }
            if g < s.gap.0 { continue; }
            let la = -0.5 * ((a[free[k]] - a[free[j]]) / s.loud).powi(2) - (s.loud / sd).ln().min(0.0);
            let mut b = (if g <= s.gap.1 { 0.0 } else { f64::MIN }, usize::MAX, g, 1usize);
            for q in start[j]..start[j + 1] {
                let base = p[q].base;
                for miss in 1..=2 {
                    let h = g / miss as f64;
                    if h < s.gap.0 || h > s.gap.1 { continue; }
                    let u = (h / base).ln() / s.wander;
                    if u.abs() > 3.5 { continue; }
                    let v = p[q].v + la - 0.5 * u * u - (s.wander * g * (2.0 * std::f64::consts::PI).sqrt() * rate[k]).ln() - if miss == 2 { s.lost } else { 0.0 };
                    if v > b.0 { b = (v, q, h * 0.5 + base * 0.5, p[q].len + 1); }
                }
            }
            if b.0 == f64::MIN { continue; }
            if b.0 > top.0 { top = (b.0, p.len()); }
            p.push(P { j: k, i: j, base: b.2, v: b.0, from: b.1, len: b.3 });
        }
        start[k + 1] = p.len();
    }
    if top.1 == usize::MAX || top.0 < s.score { return None; }
    let mut idx = vec![free[p[top.1].j]];
    let mut q = top.1;
    loop { idx.push(free[p[q].i]); if p[q].from == usize::MAX { break; } q = p[q].from; }
    idx.reverse();
    if idx.len() < s.least { return None; }
    Some(Row { idx, score: top.0, family: 0, delay: 0.0 })
}

/// Forward model of an echo: the same clicks later (or earlier) by one delay that drifts smoothly.
/// Returns the share of `b` on the best line, the delay, and the clicks of `b` on it.
pub fn copy_of(ta: &[f64], tb: &[f64], s: &Settings) -> (f64, f64, Vec<usize>) {
    let mut d: Vec<(f64, f64, usize)> = vec![];
    for (k, &v) in tb.iter().enumerate() {
        let lo = ta.partition_point(|&u| u < v - s.echo);
        for &u in &ta[lo..] { if u > v + s.echo { break; } if (v - u).abs() > 0.0015 { d.push((u, v - u, k)); } }
    }
    if d.is_empty() || tb.len() < 4 { return (0.0, 0.0, vec![]); }
    let mid = ta[ta.len() / 2];
    let mut b = (0usize, 0.0, 0.0);
    // drift up to 3 ms/s in fine steps; histogram of delays along each slope
    for q in -60..=60 {
        let sl = q as f64 * 5e-5;
        let mut r: Vec<f64> = d.iter().map(|&(u, w, _)| w - sl * (u - mid)).collect();
        r.sort_by(|x, y| x.total_cmp(y));
        let mut i = 0;
        for j in 0..r.len() { while r[j] - r[i] > 2.0 * s.tol { i += 1; } if j + 1 - i > b.0 { b = (j + 1 - i, (r[j] + r[i]) / 2.0, sl); } }
    }
    let mut on: Vec<usize> = d.iter().filter(|&&(u, w, _)| (w - b.2 * (u - mid) - b.1).abs() <= s.tol * 1.5).map(|v| v.2).collect();
    on.dedup();
    (on.len() as f64 / tb.len() as f64, b.1, on)
}

/// Rows and the family (whale) each belongs to.
pub fn rows(t: &[f64], a: &[f64], s: &Settings) -> Vec<Row> {
    let mut free: Vec<usize> = (0..t.len()).collect();
    let mut out: Vec<Row> = vec![];
    let mut fam = 0;
    while out.len() < 16 {
        let Some(mut r) = best(t, a, &free, s) else { break };
        let tr: Vec<f64> = r.idx.iter().map(|&i| t[i]).collect();
        r.family = usize::MAX;
        for o in &out {
            let to: Vec<f64> = o.idx.iter().map(|&i| t[i]).collect();
            // only the part where both click
            let (lo, hi) = (tr[0].max(to[0]) - s.echo, tr[tr.len() - 1].min(to[to.len() - 1]) + s.echo);
            let part: Vec<f64> = tr.iter().copied().filter(|&v| v >= lo && v <= hi).collect();
            if part.len() < 6 { continue; }
            let c = copy_of(&to, &part, s);
            if c.0 >= s.copy { r.family = o.family; r.delay = c.1; break; }
        }
        if r.family == usize::MAX { r.family = fam; fam += 1; }
        let used: std::collections::HashSet<usize> = r.idx.iter().copied().collect();
        free.retain(|i| !used.contains(i));
        // take out the loose echoes of this row too
        let tf: Vec<f64> = free.iter().map(|&i| t[i]).collect();
        for _ in 0..3 {
            let c = copy_of(&tr, &tf, s);
            if c.2.len() * 3 < tr.len() { break; }
            let e: std::collections::HashSet<usize> = c.2.iter().map(|&k| free[k]).collect();
            let was = free.len();
            free.retain(|i| !e.contains(i));
            if free.len() == was { break; }
            break;
        }
        out.push(r);
    }
    out
}

/// Most families whose rows run through the same moment, with `edge` seconds to spare on both sides. A row that stops before another starts is not a second whale.
pub fn at_once(t: &[f64], r: &[Row], edge: f64) -> usize {
    let span = |q: &Row| (t[q.idx[0]] + edge, t[*q.idx.last().unwrap()] - edge);
    let mut m = 0;
    for u in r.iter().map(|q| span(q).0) {
        let mut f: Vec<usize> = r.iter().filter(|q| { let (a, b) = span(q); a <= u && u <= b }).map(|q| q.family).collect();
        f.sort_unstable();
        f.dedup();
        m = m.max(f.len());
    }
    m
}
