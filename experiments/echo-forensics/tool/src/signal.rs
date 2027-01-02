//! Sound in, sharp peaks out.
use rustfft::{num_complex::Complex, FftPlanner};

/// A stretch of a longer sound: `from` = its first sample, `n` = samples of the whole. Long recordings are never held whole.
#[derive(Clone, Debug)]
pub struct Part { pub x: Vec<f32>, pub from: usize, pub n: usize }
impl Part {
    pub fn whole(x: Vec<f32>) -> Self { Part { n: x.len(), x, from: 0 } }
    /// Samples `a`..`b` of the whole sound.
    pub fn cut(&self, a: usize, b: usize) -> &[f32] { assert!(a >= self.from && b <= self.from + self.x.len(), "asked for {a}..{b}, have {}..{}", self.from, self.from + self.x.len()); &self.x[a - self.from..b - self.from] }
}

/// Second-order section, run forwards and backwards so that nothing shifts in time.
struct Biquad { b: [f64; 3], a: [f64; 2] }
impl Biquad {
    fn new(fs: f64, f: f64, q: f64, high: bool) -> Self {
        let w = 2.0 * std::f64::consts::PI * f / fs;
        let (s, c) = w.sin_cos();
        let al = s / (2.0 * q);
        let a0 = 1.0 + al;
        let k = if high { (1.0 + c) / 2.0 } else { (1.0 - c) / 2.0 };
        let m = if high { -2.0 * k } else { 2.0 * k };
        Biquad { b: [k / a0, m / a0, k / a0], a: [-2.0 * c / a0, (1.0 - al) / a0] }
    }
    fn run(&self, x: &mut [f64]) {
        let (mut z1, mut z2) = (0.0, 0.0);
        for v in x.iter_mut() {
            let i = *v;
            let o = self.b[0] * i + z1;
            z1 = self.b[1] * i - self.a[0] * o + z2;
            z2 = self.b[2] * i - self.a[1] * o;
            *v = o;
        }
    }
}

/// Fourth-order Butterworth band, zero phase. The top edge is left out when it is close to half the sample rate.
pub fn band(x: &[f32], fs: f64, lo: f64, hi: f64) -> Vec<f64> {
    let mut y: Vec<f64> = x.iter().map(|&v| v as f64).collect();
    let mut s = vec![];
    for q in [0.541196, 1.306563] {
        s.push(Biquad::new(fs, lo, q, true));
        if hi < 0.49 * fs { s.push(Biquad::new(fs, hi, q, false)); }
    }
    for f in &s { f.run(&mut y); }
    y.reverse();
    for f in &s { f.run(&mut y); }
    y.reverse();
    y
}

/// Butterworth band-pass of order 4 (8 poles), forward only: the same filter as scipy `butter(4, [lo, hi], "band")` with `sosfilt`.
/// A high-pass followed by a low-pass is not the same when the band is narrow (2 to 4.5 kHz at 10 kHz).
pub fn band_butter(x: &[f32], fs: f64, lo: f64, hi: f64) -> Vec<f64> {
    let c = |re: f64, im: f64| Complex::new(re, im);
    let (w1, w2) = (2.0 * fs * (std::f64::consts::PI * lo / fs).tan(), 2.0 * fs * (std::f64::consts::PI * hi / fs).tan());
    let (bw, w0) = (w2 - w1, (w1 * w2).sqrt());
    let mid = 2.0 * (w0 / (2.0 * fs)).atan();
    let mut y: Vec<f64> = x.iter().map(|&v| v as f64).collect();
    for k in [5.0, 7.0] {
        let p = Complex::from_polar(1.0, std::f64::consts::PI * k / 8.0) * (bw / 2.0);
        let r = (p * p - c(w0 * w0, 0.0)).sqrt();
        for s in [p + r, p - r] {
            let z = (c(2.0 * fs, 0.0) + s) / (c(2.0 * fs, 0.0) - s);
            let (a1, a2) = (-2.0 * z.re, z.norm_sqr());
            let e = Complex::from_polar(1.0, -mid);
            let g = (c(1.0, 0.0) + e * a1 + e * e * a2).norm() / (c(1.0, 0.0) - e * e).norm();
            let (mut u1, mut u2) = (0.0, 0.0);
            for v in &mut y { let i = *v * g; let o = i + u1; u1 = u2 - a1 * o; u2 = -i - a2 * o; *v = o; }
        }
    }
    y
}

/// Squared envelope (analytic signal).
pub fn power(y: &[f64]) -> Vec<f64> {
    let n = y.len();
    let mut p = FftPlanner::new();
    let mut z: Vec<Complex<f64>> = y.iter().map(|&v| Complex::new(v, 0.0)).collect();
    p.plan_fft_forward(n).process(&mut z);
    for (i, v) in z.iter_mut().enumerate() { *v *= if i == 0 || 2 * i == n { 1.0 } else if 2 * i < n { 2.0 } else { 0.0 }; }
    p.plan_fft_inverse(n).process(&mut z);
    z.iter().map(|v| v.norm_sqr() / (n * n) as f64).collect()
}

pub fn median(v: &mut [f64]) -> f64 {
    if v.is_empty() { return f64::NAN; }
    let m = v.len() / 2;
    *v.select_nth_unstable_by(m, |a, b| a.total_cmp(b)).1
}

#[derive(Clone, Copy, Debug)]
pub struct Click { pub t: f64, pub level: f64, pub sharp: f64 }

/// Smoothed energy and its level in dB over the running median (blocks of 10 ms, 2 s wide).
pub fn level(x: &[f32], fs: f64, lo: f64, hi: f64) -> (Vec<f64>, Vec<f64>) {
    let y = band(x, fs, lo, hi);
    let w = ((0.0008 * fs).round() as usize).max(1);
    let (n, h) = (y.len(), w / 2);
    let mut c = vec![0.0; n + 1];
    for i in 0..n { c[i + 1] = c[i] + y[i] * y[i]; }
    let e: Vec<f64> = (0..n).map(|i| { let a = i.saturating_sub(h); let b = (i + w - h).min(n); (c[b] - c[a]) / (b - a) as f64 }).collect();
    let bl = (0.01 * fs).round() as usize;
    let m: Vec<f64> = e.chunks(bl).map(|c| median(&mut c.to_vec())).collect();
    let bg: Vec<f64> = (0..m.len()).map(|i| median(&mut m[i.saturating_sub(100)..(i + 101).min(m.len())].to_vec())).collect();
    let l = e.iter().enumerate().map(|(i, v)| 10.0 * (v / (bg[i / bl] + 1e-20) + 1e-9).log10()).collect();
    (e, l)
}

/// Peaks `min` dB or more over the background, the loudest within `dead` seconds.
pub fn clicks(x: &[f32], fs: f64, lo: f64, hi: f64, min: f64, dead: f64) -> Vec<Click> {
    let (e, l) = level(x, fs, lo, hi);
    let mut p: Vec<usize> = (1..l.len().saturating_sub(1)).filter(|&i| l[i] >= min && l[i] > l[i - 1] && l[i] >= l[i + 1]).collect();
    p.sort_by(|&a, &b| l[b].total_cmp(&l[a]));
    let d = (dead * fs) as usize;
    let mut taken = vec![false; l.len()];
    let mut keep = vec![];
    for i in p {
        if taken[i] { continue; }
        for v in &mut taken[i.saturating_sub(d)..(i + d + 1).min(l.len())] { *v = true; }
        keep.push(i);
    }
    keep.sort_unstable();
    let s = |a: f64| (a * fs) as usize;
    keep.iter().map(|&i| {
        let sum = |a: usize, b: usize| e[a..b.min(e.len())].iter().sum::<f64>();
        let sharp = sum(i.saturating_sub(s(0.0015)), i + s(0.003)) / (sum(i.saturating_sub(s(0.005)), i + s(0.025)) + 1e-30);
        Click { t: i as f64 / fs, level: l[i], sharp }
    }).collect()
}

/// Whitened autocorrelation of the sound from 3 ms before to 22 ms after each click, averaged; 0 to 20 ms in steps of .1 ms.
/// A pulse made inside the head stays at one delay and repeats, weaker, at twice that delay.
pub fn pulse(x: &[f32], fs: f64, at: &[f64], lo: f64, hi: f64) -> Vec<f64> {
    let n = 4096usize.max((0.05 * fs) as usize).next_power_of_two();
    let mut pl = FftPlanner::<f64>::new();
    let (f, g) = (pl.plan_fft_forward(n), pl.plan_fft_inverse(n));
    let y = band(x, fs, lo, hi);
    let df = fs / n as f64;
    let half = ((30.0 * 10000.0 / 4096.0) / df).round() as usize;
    let (mut out, mut m) = (vec![0.0; 200], 0.0);
    for &t in at {
        let c = (t * fs).round() as isize;
        let (a, b) = (c - (0.003 * fs) as isize, c + (0.022 * fs) as isize);
        if a < 0 || b as usize > y.len() { continue; }
        // centre on the strongest sample within 3 ms
        let k = (a..c + (0.003 * fs) as isize + 1).filter(|&i| (i as usize) < y.len()).max_by(|&i, &j| y[i as usize].abs().total_cmp(&y[j as usize].abs())).unwrap();
        let (a, b) = (k - (0.003 * fs) as isize, k + (0.022 * fs) as isize);
        if a < 0 || b as usize > y.len() { continue; }
        let mut z = vec![Complex::new(0.0, 0.0); n];
        for (q, i) in (a as usize..b as usize).enumerate() { z[q].re = y[i]; }
        f.process(&mut z);
        let p: Vec<f64> = z[..n / 2 + 1].iter().map(|v| v.norm_sqr()).collect();
        let mut s = vec![0.0; p.len() + 1];
        for i in 0..p.len() { s[i + 1] = s[i] + p[i]; }
        for v in z.iter_mut() { *v = Complex::new(0.0, 0.0); }
        for i in 1..p.len() {
            let fr = i as f64 * df;
            if fr > lo && fr < hi {
                let (u, v) = (i.saturating_sub(half), (i + half + 1).min(p.len()));
                z[i].re = p[i] / ((s[v] - s[u]) / (2 * half + 1) as f64 + 1e-30);
            }
        }
        g.process(&mut z);
        let z0 = z[0].norm();
        for (j, o) in out.iter_mut().enumerate() {
            let u = j as f64 * 1e-4 * fs;
            let (i, r) = (u.floor() as usize, u.fract());
            *o += (z[i].norm() * (1.0 - r) + z[i + 1].norm() * r) / z0;
        }
        m += 1.0;
    }
    for o in out.iter_mut() { *o /= f64::max(m, 1.0); }
    out
}

/// What `pulse` gives for white noise. The curve is not flat (it favours 7 to 11 ms), so divide by it before reading a delay.
pub fn flat(fs: f64, lo: f64, hi: f64) -> Vec<f64> {
    let mut s = 0x9E3779B97F4A7C15u64;
    let mut r = || { s ^= s << 13; s ^= s >> 7; s ^= s << 17; (s >> 11) as f64 / (1u64 << 53) as f64 };
    let n = (60.0 * fs) as usize;
    let x: Vec<f32> = (0..n).map(|_| ((-2.0 * (r() + 1e-12).ln()).sqrt() * (6.283185307179586 * r()).cos()) as f32).collect();
    let at: Vec<f64> = (0..1500).map(|i| 0.5 + i as f64 * 0.039).collect();
    pulse(&x, fs, &at, lo, hi)
}

#[cfg(test)]
mod tests {
    /// Impulse response against scipy.signal.butter + sosfilt, samples 0, 1, 5, 20 and 60.
    #[test]
    fn band_as_scipy() {
        let mut x = vec![0f32; 64];
        x[0] = 1.0;
        for (fs, lo, hi, want) in [(10000.0,2000.0,4500.0, [9.398085143379e-02, -2.413576836968e-01, -1.369018124603e-01, -2.622786325296e-02, -6.475926146012e-04]),
            (48000.0,2000.0,20000.0, [3.468218078469e-01, 2.403237377601e-01, -1.909969050236e-01, -3.339886333238e-02, 8.443253201407e-04])] {
            let y = super::band_butter(&x, fs, lo, hi);
            for (k, w) in [0usize, 1, 5, 20, 60].iter().zip(want) { assert!((y[*k] - w).abs() < 1e-9, "{fs} {k}: {} {w}", y[*k]); }
        }
    }
}
