//! Is a click of a group only the echo of an earlier click? An echo keeps its distance after other clicks too, and never comes before them. Rule of whales2human T-4250, unchanged.
use crate::signal::{self, Part};

/// Distances moved by these many ms: 0 is the look, the other four say what chance gives.
pub const MOVES: [i64; 5] = [0, 30, 45, -30, -45];

/// Loudest sample of every ms, dB over the median, and blocks per second (1,000 unless the rate is not a multiple of 1,000).
pub fn level(x: &[f32], fs: f64, lo: f64, hi: f64) -> (Vec<f64>, f64) {
    let y = signal::band_butter(x, fs, lo, hi.min(0.45 * fs));
    let h = (fs / 1000.0).floor().max(1.0) as usize;
    let mut d: Vec<f64> = y.chunks_exact(h).map(|c| 20.0 * (c.iter().fold(0.0, |a: f64, v| a.max(v.abs())) + 1e-12).log10()).collect();
    let m = middle(&d);
    d.iter_mut().for_each(|v| *v -= m);
    (d, fs / h as f64)
}
fn middle(v: &[f64]) -> f64 {
    let mut s = v.to_vec();
    if s.is_empty() { return f64::NAN; }
    s.sort_by(f64::total_cmp);
    let n = s.len();
    if n % 2 == 1 { s[n / 2] } else { (s[n / 2 - 1] + s[n / 2]) / 2.0 }
}
/// Peaks `least` dB or more, the loudest within `apart` blocks.
pub fn peaks(d: &[f64], least: f64, apart: usize) -> Vec<usize> {
    let mut p = vec![];
    let mut i = 1;
    while i + 1 < d.len() {
        if d[i] > d[i - 1] {
            let mut j = i;
            while j + 1 < d.len() && d[j + 1] == d[i] { j += 1; }
            if j + 1 < d.len() && d[j + 1] < d[i] && d[i] >= least { p.push((i + j) / 2); }
            i = j + 1;
        } else { i += 1; }
    }
    let mut by: Vec<usize> = (0..p.len()).collect();
    by.sort_by(|&a, &b| d[p[a]].total_cmp(&d[p[b]]).then(a.cmp(&b)));
    let mut keep = vec![true; p.len()];
    for &k in by.iter().rev() {
        if !keep[k] { continue; }
        for q in (0..k).rev() { if p[k] - p[q] < apart { keep[q] = false; } else { break; } }
        for q in k + 1..p.len() { if p[q] - p[k] < apart { keep[q] = false; } else { break; } }
    }
    p.into_iter().zip(keep).filter(|v| v.1).map(|v| v.0).collect()
}
/// For each of `MOVES`: (which click, its distance in ms from the click it copies). `u`: the clicks, in blocks of `d`.
pub fn echoes(d: &[f64], pk: &[usize], u: &[usize]) -> Vec<Vec<(usize, i64)>> {
    let m = d.len() as i64;
    let at = |p: i64, w: i64| if p + w >= 0 && p - w < m { d[(p - w).max(0) as usize..(p + w + 1).min(m) as usize].iter().copied().fold(f64::MIN, f64::max) } else { -99.0 };
    let local = |p: i64| p - 9 >= 0 && p + 25 < m && { let v = at(p, 8); v >= 8.0 && v >= middle(&d[(p - 60).max(0) as usize..(p + 60).min(m) as usize]) + 6.0 };
    let l: Vec<f64> = u.iter().map(|&k| at(k as i64, 4)).collect();
    let mut out = vec![vec![]; MOVES.len()];
    if u.is_empty() { return out; }
    let (first, last) = (u[0] as i64, u[u.len() - 1] as i64);
    for i in 0..u.len() {
        for b in i + 1..u.len() {
            let (ui, ub) = (u[i] as i64, u[b] as i64);
            let gap = ub - ui;
            if !(46..=700).contains(&gap) || l[b] > l[i] - 3.0 { continue; }
            let mut r: Vec<i64> = pk.iter().filter(|&&k| d[k] >= l[i] - 6.0).map(|&k| k as i64).chain((0..u.len()).filter(|&c| c != b && l[c] >= l[i] - 6.0).map(|c| u[c] as i64)).collect();
            r.sort_unstable();
            r.dedup();
            r.retain(|&k| (k - ui).abs().min((k - ub).abs()) > 12 && k >= first - 2000 && k <= last + 2000);
            let r: Vec<i64> = (0..r.len()).filter(|&k| k == 0 || r[k] - r[k - 1] > 12).map(|k| r[k]).collect();
            for (s, o) in MOVES.iter().zip(&mut out) {
                let q: Vec<i64> = r.iter().copied().filter(|k| k - gap - s >= 9 && k + gap + s + 25 < m).collect();
                if q.len() < 2 { continue; }
                let after = q.iter().filter(|&&k| local(k + gap + s)).count();
                let before = q.iter().filter(|&&k| local(k - gap - s)).count();
                if after >= 2 && after as f64 >= 0.6 * q.len() as f64 && before as f64 <= 0.3 * q.len() as f64 { o.push((b, gap)); }
            }
        }
    }
    out
}
/// One group of a long sound: the same as `echoes`, on the 3 s around it.
pub fn group(x: &Part, fs: f64, t: &[f64], lo: f64, hi: f64) -> Option<Vec<Vec<(usize, i64)>>> {
    let a = ((t[0] - 3.0).max(0.0) * fs) as usize;
    let b = (((t[t.len() - 1] + 3.0) * fs) as usize).min(x.n);
    if fs < 9000.0 || a + fs as usize / 10 > b { return None; }
    let (d, r) = level(x.cut(a, b), fs, lo, hi);
    let u: Vec<usize> = t.iter().map(|v| ((v - a as f64 / fs) * r).max(0.0) as usize).filter(|&v| v < d.len()).collect();
    Some(echoes(&d, &peaks(&d, 12.0, 30), &u))
}
