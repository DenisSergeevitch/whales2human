//! Distance of a steady low noise (a ship) from the stripes its seabed echoes draw in the sound, over the real seabed, one or two bounces.
//! One deep microphone gives no direction: the bearing must be known. Not proven: 2 of 4 fresh ships heard, none passed.
use crate::{track::Seabed, water::{Rays, Water}};
use rayon::prelude::*;
use rustfft::{num_complex::Complex, FftPlanner};
pub const BLOCK: f64 = 16.0;
const T0: f64 = 0.05;
const DT: f64 = 0.004;
const NT: usize = 325;
const DF: f64 = 0.25;

#[derive(Clone, Debug)]
pub struct Set { pub depth: f64, pub height: f64, pub source: f64, pub lo: f64, pub hi: f64, pub near: f64, pub far: f64, pub step: f64 }
impl Default for Set { fn default() -> Self { Set { depth: 891.0, height: 6.0, source: 5.0, lo: 20.0, hi: 100.0, near: 3000.0, far: 14000.0, step: 100.0 } } }

fn median(v: &mut [f64]) -> f64 { let n = v.len(); let h = n / 2; let m = *v.select_nth_unstable_by(h, f64::total_cmp).1; if n % 2 == 1 { m } else { (m + v[..h].iter().copied().fold(f64::MIN, f64::max)) / 2.0 } }
fn hann(n: usize) -> Vec<f64> { (0..n).map(|i| 0.5 - 0.5 * (2.0 * std::f64::consts::PI * i as f64 / (n - 1) as f64).cos()).collect() }
/// Running median, shorter windows at the ends.
fn around(v: &[f64], half: usize) -> Vec<f64> { (0..v.len()).map(|i| median(&mut v[i.saturating_sub(half)..(i + half + 1).min(v.len())].to_vec())).collect() }

/// Strength of the stripes of every echo delay (0.05 to 1.35 s) in every block of 16 s, in standard deviations of that delay over the recording.
pub fn stripes(x: &[f32], fs: f64, s: &Set) -> Vec<Vec<f64>> {
    let (n, blk) = ((4.0 * fs) as usize, (BLOCK * fs) as usize);
    let (a, b) = ((s.lo / DF) as usize, (s.hi / DF) as usize);
    let (w, fft) = (hann(n), FftPlanner::<f64>::new().plan_fft_forward(n));
    let level: Vec<Vec<f64>> = x.par_chunks_exact(blk).map(|c| {
        let m = c.iter().map(|&v| v as f64).sum::<f64>() / blk as f64;
        let p: Vec<Vec<f64>> = (0..7).map(|j| { let o = (2.0 * fs) as usize * j; let mut y: Vec<Complex<f64>> = (0..n).map(|i| Complex::new((c[o + i] as f64 - m) * w[i], 0.0)).collect(); fft.process(&mut y); y[a..b].iter().map(|v| v.norm_sqr()).collect() }).collect();
        (0..b - a).map(|k| 10.0 * (median(&mut p.iter().map(|q| q[k]).collect::<Vec<_>>()) + 1e-30).log10()).collect()
    }).collect();
    let bands: Vec<Vec<f64>> = (0..b - a).into_par_iter().map(|k| { let v: Vec<f64> = level.iter().map(|l| l[k]).collect(); let m = around(&v, 30); v.iter().zip(&m).map(|(x, y)| x - y).collect() }).collect();
    let h = hann(b - a);
    let e: Vec<Vec<f64>> = (0..level.len()).into_par_iter().map(|t| {
        let v: Vec<f64> = bands.iter().map(|q| q[t]).collect();
        let m = around(&v, 40);
        let mut u: Vec<f64> = v.iter().zip(&m).map(|(x, y)| (x - y).clamp(-6.0, 6.0)).collect();
        let c = u.iter().sum::<f64>() / u.len() as f64;
        u.iter_mut().zip(&h).for_each(|(x, w)| *x = (*x - c) * w);
        let o: Vec<f64> = (0..NT).map(|i| { let q = 2.0 * std::f64::consts::PI * (T0 + DT * i as f64) * DF; let (r, z) = u.iter().enumerate().fold((0.0, 0.0), |g, (k, &v)| { let (sn, cs) = (q * k as f64).sin_cos(); (g.0 + v * cs, g.1 + v * sn) }); r.hypot(z) }).collect();
        let m = median(&mut o.clone()).max(1e-12);
        o.iter().map(|v| (v / m).clamp(0.3, 8.0).ln()).collect()
    }).collect();
    let norm: Vec<(f64, f64)> = (0..NT).map(|i| { let mut v: Vec<f64> = e.iter().map(|q| q[i]).collect(); let m = v.iter().sum::<f64>() / v.len() as f64; let d = (v.iter().map(|x| (x - m).powi(2)).sum::<f64>() / v.len() as f64).sqrt(); (median(&mut v), d + 1e-6) }).collect();
    e.iter().map(|q| q.iter().zip(&norm).map(|(x, n)| (x - n.0) / n.1).collect()).collect()
}
fn look(row: &[f64], d: f64) -> f64 { let j = (((d - T0) / DT).round().max(1.0) as usize).min(NT - 2); row[j - 1].max(row[j]).max(row[j + 1]) }

pub struct Sea { pub seabed: Seabed, rays: Rays, s: Set }
impl Sea {
    pub fn new(seabed: Seabed, w: &Water, s: &Set) -> Self { let deep = seabed.d.iter().copied().fold(s.depth, f64::max) + 50.0; Sea { rays: Rays::new(w, deep, s.far + 500.0), seabed, s: s.clone() } }
    fn floor(&self, d: f64, bearing: f64) -> f64 { if self.seabed.d.is_empty() { return self.s.depth; } let n = self.seabed.az; let u = bearing.rem_euclid(360.0) / 360.0 * n as f64; let (k, f) = (u as usize % n, u.fract()); self.seabed.at(d, k, self.s.depth) * (1.0 - f) + self.seabed.at(d, (k + 1) % n, self.s.depth) * f }
    /// Delay behind the direct sound of the first bounce, and of the second behind the first. Shortest ways in the upright plane through ship and microphone.
    pub fn delays(&self, r: f64, bearing: f64) -> [f64; 2] {
        const N: usize = 121;
        let m = self.s.depth - self.s.height;
        let d: Vec<f64> = (0..N).map(|i| r * i as f64 / (N - 1) as f64).collect(); // from the ship
        let b: Vec<f64> = d.iter().map(|x| self.floor(r - x, bearing)).collect();
        let go: Vec<f64> = d.iter().zip(&b).map(|(&x, &z)| self.rays.direct(self.s.source, z, x)).collect();
        let home: Vec<f64> = d.iter().zip(&b).map(|(&x, &z)| self.rays.surface(z, m, r - x)).collect();
        let one = go.iter().zip(&home).map(|(a, b)| a + b).fold(f64::MAX, f64::min);
        let mut two = f64::MAX;
        for i in 0..N { for j in i..N { two = two.min(go[i] + self.rays.surface(b[i], b[j], d[j] - d[i]) + home[j]); } }
        [one - self.rays.direct(self.s.source, m, r), two - one]
    }
}
/// Best smooth way through distance. `bearing` one per block. Returns distances and the mean strength along the way.
pub fn follow(e: &[Vec<f64>], bearing: &[f64], sea: &Sea) -> (Vec<f64>, f64) { path(e, &table(bearing, sea), sea) }
/// Delays for every fourth block and every distance.
pub fn table(bearing: &[f64], sea: &Sea) -> Vec<Vec<[f64; 2]>> { let n = ((sea.s.far - sea.s.near) / sea.s.step) as usize + 1; bearing.par_iter().step_by(4).map(|&b| (0..n).map(|i| sea.delays(sea.s.near + sea.s.step * i as f64, b)).collect()).collect() }
pub fn path(e: &[Vec<f64>], tab: &[Vec<[f64; 2]>], sea: &Sea) -> (Vec<f64>, f64) {
    let n = tab[0].len();
    let see = |t: usize| -> [Vec<f64>; 2] { let q = &tab[(t / 4).min(tab.len() - 1)]; [0, 1].map(|p| q.iter().map(|d| look(&e[t], d[p])).collect()) };
    let mut s = see(0);
    let mut back: Vec<[Vec<(usize, usize)>; 2]> = vec![];
    let most = (12.5 * BLOCK / sea.s.step).round().max(1.0) as isize;
    for t in 1..e.len() {
        let v = see(t);
        let stay: [Vec<(f64, usize)>; 2] = [0, 1].map(|p| (0..n).map(|i| (-most..=most).filter_map(|z| { let j = i as isize + z; (j >= 0 && j < n as isize).then(|| (s[p][j as usize] - 0.15 * z.abs() as f64 * 2.0 / most as f64, j as usize)) }).fold((f64::MIN, i), |a, b| if b.0 > a.0 { b } else { a })).collect());
        let mut b: [Vec<(usize, usize)>; 2] = [vec![(0, 0); n], vec![(0, 0); n]];
        for p in 0..2 { for i in 0..n { let (own, other) = (stay[p][i], stay[1 - p][i]); let (g, f) = if other.0 - 3.0 > own.0 { (other.0 - 3.0, (1 - p, other.1)) } else { (own.0, (p, own.1)) }; b[p][i] = f; s[p][i] = g + v[p][i]; } }
        back.push(b);
    }
    let (mut p, mut i, mut g) = (0, 0, f64::MIN);
    for q in 0..2 { for j in 0..n { if s[q][j] > g { g = s[q][j]; p = q; i = j; } } }
    let mut o = vec![sea.s.near + sea.s.step * i as f64];
    for b in back.iter().rev() { let f = b[p][i]; p = f.0; i = f.1; o.push(sea.s.near + sea.s.step * i as f64); }
    o.reverse();
    (o, g / e.len() as f64)
}
/// Strength along known distances, the better bounce at each moment after smoothing over 9 blocks.
pub fn along(e: &[Vec<f64>], d: &[[f64; 2]]) -> f64 {
    let n = e.len();
    let sm = |p: usize| -> Vec<f64> { let v: Vec<f64> = (0..n).map(|t| look(&e[t], d[t][p])).collect(); (0..n).map(|t| v[t.saturating_sub(4)..(t + 5).min(n)].iter().sum::<f64>() / 9.0).collect() };
    sm(0).iter().zip(sm(1)).map(|(a, b)| a.max(b)).sum::<f64>() / n as f64
}
