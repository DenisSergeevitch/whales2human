//! Does one call have an echo of its own? Its clicks together against the same clicks moved in time.
use crate::signal;

pub struct Echo { pub p: f64, pub delay: f64, pub over: f64, pub limit: f64,
    /// level at the listed clicks, dB over the median: near 0 means that the times do not belong to this sound
    pub click: f64 }
/// Peak level within .75 ms of every ms, dB over the median.
pub fn envelope(x: &[f32], fs: f64, lo: f64, hi: f64) -> Vec<f32> {
    let e: Vec<f64> = signal::band(x, fs, lo, hi).iter().map(|v| v.abs()).collect();
    let mut m: Vec<f64> = e.iter().step_by(7).copied().collect();
    let med = signal::median(&mut m).max(1e-12);
    let n = (e.len() as f64 / fs * 1e3) as usize;
    (0..n).map(|i| { let a = ((i as f64 - 0.75).max(0.0) * fs / 1e3) as usize; let b = (((i as f64 + 0.75) * fs / 1e3) as usize + 1).min(e.len()); (20.0 * (e[a..b].iter().copied().fold(0.0, f64::max) / med + 1e-6).log10()).clamp(0.0, 40.0) as f32 }).collect()
}
/// Level table with the call's own clicks taken out, forwards and backwards.
struct View { fore: Vec<f32>, back: Vec<f32> }
impl View {
    fn new(e: &[f32], at: &[f64]) -> Self {
        let mut fore = e.to_vec();
        for t in at { let c = (t * 1e3).round() as isize; for i in (c - 6).max(0)..(c + 7).min(e.len() as isize) { fore[i as usize] = f32::NAN; } }
        let back = fore.iter().rev().copied().collect();
        View { fore, back }
    }
    fn curve(&self, at: &[f64], from: usize, upto: usize, steady: bool) -> Vec<f32> {
        let a = after(&self.fore, at, from, upto);
        if !steady { return a; }
        // the same clicks looked at backwards: a steady pace is as strong there, an echo is not
        let n = self.fore.len() as f64 - 1.0;
        let b = after(&self.back, &at.iter().map(|t| n / 1e3 - t).collect::<Vec<_>>(), from, upto);
        // largest of 25 neighbours, in two sweeps of blocks
        let (w, m) = (25, b.len());
        let g = |i: isize| if i < 0 || i as usize >= m { 0.0 } else { b[i as usize].max(0.0) };
        let len = m + w;
        let (mut l, mut r) = (vec![0f32; len], vec![0f32; len]);
        for i in 0..len { let v = g(i as isize - 12); l[i] = if i % w == 0 { v } else { l[i - 1].max(v) }; }
        for i in (0..len).rev() { let v = g(i as isize - 12); r[i] = if i % w == w - 1 || i == len - 1 { v } else { r[i + 1].max(v) }; }
        (0..m).map(|i| if a[i] <= -9.0 { -9.0 } else { a[i] - r[i].max(l[i + w - 1]) }).collect()
    }
}
fn after(e: &[f32], at: &[f64], from: usize, upto: usize) -> Vec<f32> {
    let (mut s, mut n) = (vec![0f32; upto - from], vec![0f32; upto - from]);
    for t in at {
        let k = (t * 1e3).round().max(0.0) as usize + from;
        if k >= e.len() { continue; }
        for ((s, n), &v) in s.iter_mut().zip(n.iter_mut()).zip(&e[k..(k + upto - from).min(e.len())]) { let ok = v == v; *s += if ok { v } else { 0.0 }; *n += ok as u8 as f32; }
    }
    let least = 0.7 * at.len() as f32;
    // over the mean of 40 ms on both sides, so that a loud patch is no echo
    let (mut a, mut b) = (vec![0f64; s.len() + 1], vec![0f64; s.len() + 1]);
    for i in 0..s.len() { let ok = n[i] >= least; if ok { s[i] /= n[i]; } else { s[i] = f32::NAN; } a[i + 1] = a[i] + if ok { s[i] as f64 } else { 0.0 }; b[i + 1] = b[i] + ok as u8 as f64; }
    (0..s.len()).map(|i| { if s[i].is_nan() { return -9.0; } let (x, y) = (i.saturating_sub(40), (i + 41).min(s.len())); s[i] - ((a[y] - a[x]) / (b[y] - b[x])) as f32 }).collect()
}
struct Rng(u64);
impl Rng { fn next(&mut self) -> f64 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 7; self.0 ^= self.0 << 17; (self.0 >> 11) as f64 / (1u64 << 53) as f64 } }
/// `e` from `envelope`, `at` click times of one call, delays `from`..`upto` ms, `n` draws. Every draw moves each click by 10 to 40 ms.
pub fn echo(e: &[f32], at: &[f64], from: usize, upto: usize, n: usize, seed: u64, steady: bool) -> Echo {
    let click = at.iter().map(|t| { let c = (t * 1e3).round().max(0.0) as usize; e[c.saturating_sub(3).min(e.len())..(c + 4).min(e.len())].iter().copied().fold(0.0, f32::max) as f64 }).sum::<f64>() / at.len() as f64;
    let w = View::new(e, at);
    let s = w.curve(at, from, upto, steady);
    let (i, m) = s.iter().enumerate().fold((0, -9f32), |a, (i, &v)| if v > a.1 { (i, v) } else { a });
    let mut g = Rng(seed | 1);
    for _ in 0..8 { g.next(); }
    // stops when 40 draws did as well: such a call will never count
    let (mut z, mut hit) = (vec![], 0);
    while z.len() < n && (hit < 40 || z.len() < 100) {
        let q: Vec<f64> = at.iter().map(|t| { let d = 0.01 + 0.03 * g.next(); t + if g.next() < 0.5 { -d } else { d } }).collect();
        z.push(w.curve(&q, from, upto, steady).into_iter().fold(-9.0, f32::max));
        hit += (z[z.len() - 1] >= m) as usize;
    }
    let p = (1 + hit) as f64 / (z.len() + 1) as f64;
    z.sort_by(|a, b| a.total_cmp(b));
    Echo { click, p, delay: (i + from) as f64, over: m as f64, limit: z[((z.len() as f64 * 0.99) as usize).min(z.len() - 1)] as f64 }
}
/// Strength by delay (ms from `from`) of one call, dB over its surroundings; -9 = not seen.
pub fn strength(e: &[f32], at: &[f64], from: usize, upto: usize, steady: bool) -> Vec<f32> {
    View::new(e, at).curve(at, from, upto, steady)
}
fn path(v: &[(f64, Vec<f32>)], turn: &[usize], rate: f64) -> (f64, Vec<usize>) {
    let n = v[0].1.len();
    let g = |i: usize, j: usize| v[i].1[(j + turn[i]) % n];
    let mut best: Vec<f32> = (0..n).map(|j| g(0, j)).collect();
    let mut back: Vec<Vec<u32>> = vec![];
    for i in 1..v.len() {
        let w = ((rate * (v[i].0 - v[i - 1].0)).ceil() as usize + 3).min(n);
        // highest value within w on both sides, by a sliding queue
        let (mut q, mut from, mut o): (std::collections::VecDeque<usize>, Vec<u32>, Vec<f32>) = (Default::default(), vec![0; n], vec![0.0; n]);
        let mut next = 0;
        for j in 0..n {
            while next < n && next <= j + w { while q.back().is_some_and(|&b| best[b] <= best[next]) { q.pop_back(); } q.push_back(next); next += 1; }
            while q.front().is_some_and(|&b| b + w < j) { q.pop_front(); }
            let b = *q.front().unwrap();
            from[j] = b as u32;
            o[j] = best[b] + g(i, j);
        }
        best = o;
        back.push(from);
    }
    let (mut j, m) = best.iter().enumerate().fold((0, f32::MIN), |a, (i, &x)| if x > a.1 { (i, x) } else { a });
    let mut p = vec![j];
    for f in back.iter().rev() { j = f[j] as usize; p.push(j); }
    p.reverse();
    (m as f64, p)
}
/// Calls of one whale: (time s, strength by delay). Delay of each, the share of the limit it reaches, and the chance of so strong a path when every call is turned round at random.
pub fn follow(v: &[(f64, Vec<f32>)], limit: &[f64], rate: f64, draws: usize, seed: u64) -> (f64, Vec<(usize, f64)>) {
    let u: Vec<(f64, Vec<f32>)> = v.iter().zip(limit).map(|((t, c), &l)| (*t, c.iter().map(|&x| (x / l.max(1.0) as f32).clamp(0.0, 1.3)).collect())).collect();
    let n = u[0].1.len();
    let (m, p) = path(&u, &vec![0; u.len()], rate);
    let mut g = Rng(seed | 1);
    for _ in 0..8 { g.next(); }
    let over = (0..draws).filter(|_| { let turn: Vec<usize> = u.iter().map(|_| (g.next() * n as f64) as usize).collect(); path(&u, &turn, rate).0 >= m }).count();
    ((1 + over) as f64 / (draws + 1) as f64, p.iter().enumerate().map(|(i, &j)| (j, u[i].1[j] as f64)).collect())
}
