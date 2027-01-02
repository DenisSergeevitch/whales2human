//! From a track of echo delays, and anything else that is known, back to where the whale can have been.
use crate::water::{Rays, Water};
use rayon::prelude::*;

/// Seabed depth by distance and compass direction. `az` evenly spaced from north. Flat if empty.
#[derive(Clone, Debug, Default)]
pub struct Seabed { pub r: Vec<f64>, pub az: usize, pub d: Vec<f64> }
impl Seabed {
    /// Rows: distance, then depths in evenly spaced directions from north.
    pub fn parse(s: &str) -> Result<Self, String> {
        let mut b = Seabed::default();
        for l in s.lines().filter(|l| !l.trim().is_empty() && !l.starts_with('#')) {
            let v: Vec<f64> = l.split_whitespace().map(|x| x.parse().map_err(|_| format!("bad seabed row: {l}"))).collect::<Result<_, _>>()?;
            if v.len() < 3 || v.len() % 2 == 0 || (b.az > 0 && v.len() - 1 != b.az) || v.iter().any(|x| !x.is_finite()) { return Err(format!("bad seabed row: {l}")); }
            b.az = v.len() - 1; b.r.push(v[0]); b.d.extend(&v[1..]);
        }
        if b.r.len() < 2 || b.r.windows(2).any(|w| w[1] <= w[0]) { return Err("seabed distances must rise".into()); }
        Ok(b)
    }
    /// Depth `x` metres from the microphone towards direction `k` (negative: behind it), shifted to `water` at the microphone.
    pub fn at(&self, x: f64, k: usize, water: f64) -> f64 {
        if self.d.is_empty() { return water; }
        let (k, x) = if x < 0.0 { ((k + self.az / 2) % self.az, -x) } else { (k, x) };
        let i = self.r.partition_point(|&v| v <= x).clamp(1, self.r.len() - 1);
        let f = ((x - self.r[i - 1]) / (self.r[i] - self.r[i - 1])).clamp(0.0, 1.0);
        (self.d[(i - 1) * self.az + k] * (1.0 - f) + self.d[i * self.az + k] * f + water - self.d[k]).max(5.0)
    }
    fn deepest(&self, far: f64, water: f64) -> f64 { (0..self.az.max(1)).flat_map(|k| (0..=40).map(move |i| (k, far * i as f64 / 40.0))).map(|(k, x)| self.at(x, k, water)).fold(water, f64::max) }
}

/// One moment. A pair is (value, error); NaN value = not known. Delays in seconds, angles in degrees above the horizon.
#[derive(Clone, Copy, Debug)]
pub struct Moment { pub t: f64, pub line: f64, pub bounce: f64, pub angle: (f64, f64), pub echo_angle: (f64, f64), pub range: (f64, f64), pub depth: (f64, f64) }
impl Moment { pub fn new(t: f64, line: f64, bounce: f64) -> Self { let n = (f64::NAN, 1.0); Moment { t, line, bounce, angle: n, echo_angle: n, range: n, depth: n } } }

#[derive(Clone, Debug)]
pub struct Set {
    pub water: f64, pub far: f64, pub deep: f64, pub heights: Vec<f64>,
    /// errors: line and bounce in seconds, share of wild lines, error shared by the whole track (share of the delay)
    pub line: f64, pub bounce: f64, pub wild: f64, pub shared: f64,
    /// levels of movement tried, m/s, and the most a whale does
    pub vz: Vec<f64>, pub vr: Vec<f64>, pub most: (f64, f64),
    /// chance, before looking, that the line went by the seabed first
    pub late: f64,
}
impl Default for Set { fn default() -> Self { Set { water: 880.0, far: 8000.0, deep: 1700.0, heights: (5..=26).map(|h| h as f64).collect(), line: 0.008, bounce: 0.00055, wild: 0.05, shared: 0.03, vz: vec![0.2, 0.5, 1.0], vr: vec![0.4, 1.5], most: (2.5, 3.0), late: 0.5 } } }
pub const DZ: f64 = 10.0;
pub const DR: f64 = 50.0;

/// Delays of (surface, bounce, seabed then surface) for whales at depth z, distance r, direction k and every microphone height. NaN where the seabed is in the way.
pub fn delays(b: &Seabed, ray: &Rays, k: usize, zr: &[(f64, f64)], water: f64, heights: &[f64]) -> Vec<Vec<[f32; 3]>> {
    let far = zr.iter().map(|v| v.1).fold(0.0, f64::max);
    let mut xs = vec![];
    let mut x = -400.0f64;
    while x <= far + 400.0 { xs.push(x); x += (0.05 * x.abs()).clamp(1.0, 60.0); }
    let ds: Vec<f64> = xs.iter().map(|&x| b.at(x, k, water)).collect();
    let legs: Vec<Vec<(f64, f64)>> = heights.iter().map(|h| xs.iter().zip(&ds).map(|(&x, &d)| (ray.direct(d, water - h, x.abs()), ray.surface(d, water - h, x.abs()))).collect()).collect();
    let mut o = vec![vec![[f32::NAN; 3]; zr.len()]; heights.len()];
    let mut down = vec![0.0; xs.len()];
    for (q, &(z, r)) in zr.iter().enumerate() {
        if z >= b.at(r, k, water) { continue; }
        let n = xs.partition_point(|&x| x <= r + 400.0);
        for i in 0..n { down[i] = ray.direct(z, ds[i], (r - xs[i]).abs()); }
        for (h, &hh) in heights.iter().enumerate() {
            let m = water - hh;
            if (1..12).any(|i| { let f = i as f64 / 12.0; m + (z - m) * f > b.at(r * f, k, water) + 2.0 }) { continue; }
            let d = ray.direct(z, m, r);
            let (mut p, mut s) = (f64::MAX, f64::MAX);
            for i in 0..n { p = p.min(down[i] + legs[h][i].0); s = s.min(down[i] + legs[h][i].1); }
            o[h][q] = [(ray.surface(z, m, r) - d) as f32, (p - d).max(0.0) as f32, (s - d) as f32];
        }
    }
    o
}
/// Ranges: 5%, middle, 95%. `surface` = chance that the line came straight from the surface.
#[derive(Clone, Debug)]
pub struct Answer { pub z: Vec<[f64; 3]>, pub r: Vec<[f64; 3]>, pub angle: Vec<[f64; 3]>, pub echo_angle: Vec<[f64; 3]>, pub surface: f64, pub az: Vec<f64>, pub heights: Vec<f64>, pub fit: f64,
    /// every place that fits: lowest and highest depth, distance, angle, echo angle with support of at least .147 of the best
    pub limits: Vec<[[f64; 2]; 4]> }

/// Chance of moving by whole cells of `step` in `dt`, the spread kept right when it is below a cell.
fn kern(sd: f64, lim: f64, step: f64, dt: f64) -> Vec<f64> {
    let u = sd * dt / step;
    if u < 0.7 { let p = 0.5 * u * u; return vec![p, 1.0 - 2.0 * p, p]; }
    let n = (lim * dt / step).ceil() as isize;
    let v: Vec<f64> = (-n..=n).map(|i| (-0.5 * (i as f64 / u).powi(2)).exp()).collect();
    let t: f64 = v.iter().sum();
    v.iter().map(|x| x / t).collect()
}
fn spread(p: &[f32], nz: usize, nr: usize, kz: &[f64], kr: &[f64]) -> Vec<f32> {
    let (hz, hr) = (kz.len() / 2, kr.len() / 2);
    let mut a = vec![0f32; nz * nr];
    for i in 0..nz { for (q, w) in kz.iter().enumerate() {
        let Some(j) = (i + q).checked_sub(hz) else { continue };
        if j >= nz { continue; }
        let w = *w as f32;
        for (x, y) in a[i * nr..(i + 1) * nr].iter_mut().zip(&p[j * nr..(j + 1) * nr]) { *x += w * y; }
    } }
    let mut o = vec![0f32; nz * nr];
    let mut pad = vec![0f32; nr + 2 * hr];
    for i in 0..nz {
        let row = &a[i * nr..(i + 1) * nr];
        for x in pad.iter_mut() { *x = 0.0; }
        pad[hr..hr + nr].copy_from_slice(row);
        for q in 0..hr.min(nr) { pad[hr - 1 - q] = row[q]; }
        for (q, w) in kr.iter().enumerate() { let w = *w as f32; for (x, y) in o[i * nr..(i + 1) * nr].iter_mut().zip(&pad[q..q + nr]) { *x += w * y; } }
    }
    o
}

/// Moments in order of time.
pub fn solve(obs: &[Moment], b: &Seabed, w: &Water, s: &Set) -> Answer {
    let (nr, nt, naz) = ((s.far / DR) as usize, obs.len(), if b.d.is_empty() { 1 } else { b.az });
    let deepest = b.deepest(s.far + 400.0, s.water);
    let nz = (s.deep.min(deepest) / DZ) as usize;
    let ray = Rays::new(w, deepest, s.far + 400.0);
    // without a bounce the height hardly matters: one is enough
    let hs: Vec<f64> = if obs.iter().all(|o| o.bounce.is_nan()) { vec![s.heights[s.heights.len() / 2]] } else { s.heights.clone() };
    let zr: Vec<(f64, f64)> = (0..nz * nr).map(|q| ((q / nr) as f64 * DZ + DZ / 2.0, (q % nr) as f64 * DR + DR / 2.0)).collect();
    let geo: Vec<Vec<Vec<[f32; 3]>>> = (0..naz).into_par_iter().map(|k| delays(b, &ray, k, &zr, s.water, &hs)).collect();
    let mic = s.water - hs[hs.len() / 2];
    let ang: Vec<[f32; 2]> = zr.par_iter().map(|&(z, r)| [ray.angle(z, mic, r, w.at(mic), false).asin().to_degrees() as f32, ray.angle(z, mic, r, w.at(mic), true).asin().to_degrees() as f32]).collect();
    let moves: Vec<(f64, f64)> = s.vz.iter().flat_map(|&a| s.vr.iter().map(move |&c| (a, c))).collect();
    let steps: Vec<Vec<(Vec<f64>, Vec<f64>)>> = moves.iter().map(|m| (0..nt).map(|i| { let dt = if i > 0 { obs[i].t - obs[i - 1].t } else { 1.0 }; (kern(m.0, s.most.0, DZ, dt), kern(m.1, s.most.1, DR, dt)) }).collect()).collect();
    let scale: Vec<(f64, f64)> = if s.shared > 0.0 { [(-1.8, 0.06), (-0.9, 0.24), (0.0, 0.4), (0.9, 0.24), (1.8, 0.06)].iter().map(|v| (1.0 + v.0 * s.shared, v.1)).collect() } else { vec![(1.0, 1.0)] };
    let gauss = |v: f64, m: f64, sd: f64, wild: f64, span: f64| -> f64 { (1.0 - wild) * (-0.5 * ((v - m) / sd).powi(2)).exp() / (sd * 2.5066) + wild / span };
    // what does not depend on direction, height or path
    let extra: Vec<Vec<f32>> = obs.iter().map(|o| zr.iter().enumerate().map(|(q, &(z, r))| {
        let mut p = 1.0;
        let left = if q % nr > 0 { q - 1 } else { q + 1 };
        let low = if q >= nr { q - nr } else { q + nr };
        for (v, i) in [(o.angle, 0), (o.echo_angle, 1)] { if !v.0.is_nan() { let a = ang[q][i] as f64; let sd = (v.1 * v.1 + ((a - ang[left][i] as f64).powi(2) + (a - ang[low][i] as f64).powi(2)) / 12.0).sqrt(); p *= gauss(v.0, a, sd, 0.02, 180.0); } }
        if !o.range.0.is_nan() { p *= gauss(o.range.0, r, (o.range.1.powi(2) + DR * DR / 12.0).sqrt(), 1e-6, s.far); }
        if !o.depth.0.is_nan() { p *= gauss(o.depth.0, z, (o.depth.1.powi(2) + DZ * DZ / 12.0).sqrt(), 1e-6, s.deep); }
        p as f32
    }).collect()).collect();
    // likelihood of every cell at every moment; the change across a cell counts as error
    let tables = |k: usize, h: usize, late: usize, f: f64| -> (Vec<bool>, Vec<Vec<f32>>) {
        let g = &geo[k][h];
        let i = if late == 1 { 2 } else { 0 };
        let cell: Vec<(f64, f64, f64, f64)> = (0..nz * nr).map(|q| {
            let v = g[q];
            if v[0].is_nan() { return (f64::NAN, 0.0, 1.0, 1.0); }
            let near = |c: [Option<usize>; 2]| c.iter().flatten().find(|&&x| !g[x][0].is_nan()).map(|&x| ((g[x][i] - v[i]) as f64, (g[x][1] - v[1]) as f64)).unwrap_or((0.0, 0.0));
            let a = near([q.checked_sub(nr), (q + nr < nz * nr).then_some(q + nr)]);
            let c = near([(q % nr + 1 < nr).then_some(q + 1), (q % nr > 0).then(|| q - 1)]);
            (v[i] as f64 * f, v[1] as f64 * f, (s.line.powi(2) + (a.0 * a.0 + c.0 * c.0) / 12.0).sqrt(), (s.bounce.powi(2) + (a.1 * a.1 + c.1 * c.1) / 12.0).sqrt())
        }).collect();
        (cell.iter().map(|v| !v.0.is_nan()).collect(), obs.iter().zip(&extra).map(|(o, e)| cell.iter().zip(e).map(|(v, e)| {
            if v.0.is_nan() { return 0.0; }
            let mut p = *e as f64;
            if !o.line.is_nan() { p *= gauss(o.line, v.0, v.2, s.wild, 1.2); }
            if !o.bounce.is_nan() { p *= gauss(o.bounce, v.1, v.3, s.wild, 0.02); }
            p as f32
        }).collect()).collect())
    };
    let forward = |ok: &[bool], like: &[Vec<f32>], m: usize, keep: bool| -> (f64, Vec<Vec<f32>>) {
        // even over the sea surface: a ring twice as far away is twice as large
        let ring = |q: usize| if ok[q] { (q % nr) as f64 + 0.5 } else { 0.0 };
        let t0: f64 = (0..nz * nr).map(ring).sum();
        let mut f: Vec<f32> = (0..nz * nr).map(|q| (ring(q) / t0) as f32).collect();
        let (mut all, mut lw) = (vec![], 0.0);
        for i in 0..nt {
            if i > 0 { f = spread(&f, nz, nr, &steps[m][i].0, &steps[m][i].1); }
            for (x, y) in f.iter_mut().zip(&like[i]) { *x *= y; }
            let t: f64 = f.iter().map(|&x| x as f64).sum();
            if !(t > 1e-30) { return (f64::NEG_INFINITY, all); }
            lw += t.ln();
            let u = (1.0 / t) as f32;
            for x in f.iter_mut() { *x *= u; }
            if keep { all.push(f.clone()); }
        }
        (lw, all)
    };
    // every place of the microphone and both paths with one level of movement; hopeless ones (e^-25) are dropped, the rest get all levels
    let jobs: Vec<(usize, usize, usize)> = (0..naz).flat_map(|k| (0..hs.len()).flat_map(move |h| (0..2).map(move |l| (k, h, l)))).filter(|j| if j.2 == 1 { s.late > 0.0 } else { s.late < 1.0 }).collect();
    let mid = moves.len() - 1;
    let first: Vec<f64> = jobs.par_iter().map(|&(k, h, l)| scale.iter().map(|c| { let (ok, like) = tables(k, h, l, c.0); forward(&ok, &like, mid, false).0 }).fold(f64::NEG_INFINITY, f64::max)).collect();
    let top = first.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    let run: Vec<(usize, usize)> = first.iter().enumerate().filter(|v| *v.1 > top - 25.0).flat_map(|v| (0..scale.len()).map(move |c| (v.0, c))).collect();
    let weigh: Vec<(usize, usize, usize, f64)> = run.par_iter().flat_map_iter(|&(n, c)| { let (k, h, l) = jobs[n]; let (ok, like) = tables(k, h, l, scale[c].0); let prior = (scale[c].1 * if l == 1 { s.late } else { 1.0 - s.late }).ln(); (0..moves.len()).map(|m| (n, c, m, forward(&ok, &like, m, false).0 + prior)).collect::<Vec<_>>() }).collect();
    let top = weigh.iter().map(|v| v.3).fold(f64::NEG_INFINITY, f64::max);
    let nan = vec![[f64::NAN; 3]; nt];
    if top == f64::NEG_INFINITY { return Answer { z: nan.clone(), r: nan.clone(), angle: nan.clone(), echo_angle: nan, surface: f64::NAN, az: vec![0.0; naz], heights: vec![0.0; hs.len()], fit: top, limits: vec![[[f64::NAN; 2]; 4]; nt] }; }
    let mut order: Vec<(usize, usize, usize, f64)> = weigh.iter().map(|v| (v.0, v.1, v.2, (v.3 - top).exp())).collect();
    order.sort_by(|a, c| c.3.total_cmp(&a.3));
    let tot: f64 = order.iter().map(|v| v.3).sum();
    let (mut az, mut hh, mut sf) = (vec![0.0; naz], vec![0.0; hs.len()], 0.0);
    for v in &order { let (k, h, l) = jobs[v.0]; az[k] += v.3 / tot; hh[h] += v.3 / tot; if l == 0 { sf += v.3 / tot; } }
    let mut sum = 0.0;
    let best: Vec<_> = order.into_iter().take_while(|v| { let go = sum < 0.99 * tot; sum += v.3; go }).collect();
    let zero = || vec![0f64; nt * nz * nr];
    let post = best.par_iter().fold(zero, |mut o, &(n, c, m, w)| {
        let (k, h, l) = jobs[n];
        let (ok, like) = tables(k, h, l, scale[c].0);
        let fw = forward(&ok, &like, m, true).1;
        let mut bw = vec![1f32; nz * nr];
        for i in (0..nt).rev() {
            let t: f64 = fw[i].iter().zip(&bw).map(|(x, y)| (x * y) as f64).sum();
            for (x, (y, u)) in o[i * nz * nr..(i + 1) * nz * nr].iter_mut().zip(fw[i].iter().zip(&bw)) { *x += w * (y * u) as f64 / t; }
            if i > 0 {
                let mut v: Vec<f32> = bw.iter().zip(&like[i]).map(|(x, y)| x * y).collect();
                let u = v.iter().copied().fold(0f32, f32::max);
                for x in v.iter_mut() { *x /= u; }
                bw = spread(&v, nz, nr, &steps[m][i].0, &steps[m][i].1);
            }
        }
        o
    }).reduce(zero, |mut a, c| { for (x, y) in a.iter_mut().zip(&c) { *x += y; } a });
    let q = |f: &(dyn Fn(usize) -> f64 + Sync)| -> Vec<[f64; 3]> { (0..nt).into_par_iter().map(|i| {
        let p = &post[i * nz * nr..(i + 1) * nz * nr];
        let mut v: Vec<(f64, f64)> = p.iter().enumerate().filter(|x| *x.1 > 0.0).map(|(j, &x)| (f(j), x)).collect();
        v.sort_by(|a, c| a.0.total_cmp(&c.0));
        let t: f64 = v.iter().map(|x| x.1).sum();
        [0.05, 0.5, 0.95].map(|g| { let mut a = 0.0; for x in &v { a += x.1 / t; if a >= g { return x.0; } } f64::NAN })
    }).collect() };
    let limits = (0..nt).into_par_iter().map(|i| {
        let p = &post[i * nz * nr..(i + 1) * nz * nr];
        let even = |j: usize| p[j] / ((j % nr) as f64 + 0.5);
        let top = (0..nz * nr).map(even).fold(0.0, f64::max);
        let mut o = [[f64::MAX, f64::MIN]; 4];
        for j in (0..nz * nr).filter(|&j| even(j) >= 0.147 * top) { for (o, v) in o.iter_mut().zip([zr[j].0, zr[j].1, ang[j][0] as f64, ang[j][1] as f64]) { o[0] = o[0].min(v); o[1] = o[1].max(v); } }
        o
    }).collect();
    Answer { limits, z: q(&|j| zr[j].0), r: q(&|j| zr[j].1), angle: q(&|j| ang[j][0] as f64), echo_angle: q(&|j| ang[j][1] as f64), surface: sf, az, heights: hh, fit: top / nt as f64 }
}
