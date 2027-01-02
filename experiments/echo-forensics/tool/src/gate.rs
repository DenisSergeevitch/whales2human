//! The whole rule for a collection of calls: look, controls, many-tests correction, and the known traps. Rules of whales2human T-3791, unchanged.
use crate::{call, mark, signal::Part};

#[derive(Clone, Copy, Debug)]
pub struct Set { pub from: usize, pub upto: usize, pub lo: f64, pub hi: f64, pub draws: usize, pub shift: f64 }
impl Set { /// seconds of sound that `look` needs before the first and after the last click
    pub fn around(&self) -> (f64, f64) { (self.shift + 3.1, self.shift + self.upto as f64 / 1e3 + 3.1) } }
impl Default for Set { fn default() -> Self { Set { from: 40, upto: 1500, lo: 2000.0, hi: 20000.0, draws: 2000, shift: 4.0 } } }
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Word { Echo, Tail, NextClick, Undecided, NotInSound, TooShort, NoVerdict }
impl Word { pub fn text(self) -> &'static str { match self { Word::Echo => "echo", Word::Tail => "tail", Word::NextClick => "next-click", Word::Undecided => "undecided", Word::NotInSound => "not-in-sound", Word::TooShort => "too-short", Word::NoVerdict => "no-verdict" } } }
#[derive(Clone, Debug)]
pub struct Look { pub p: f64, pub delay: f64, pub over: f64, pub limit: f64, pub click: f64, pub control: [Option<f64>; 2], pub next: bool }

fn one(x: &Part, fs: f64, t: &[f64], s: &Set, upto: usize, draws: usize, seed: u64) -> Option<call::Echo> {
    let end = x.n as f64 / fs;
    let (a, b) = (t[0], t[t.len() - 1]);
    if a < 0.05 || b + s.from as f64 / 1e3 + 0.1 > end { return None; }
    let i = ((a - 3.0).max(0.0) * fs) as usize;
    let e = (((b + upto as f64 / 1e3 + 3.0).min(end)) * fs) as usize;
    let v = call::envelope(x.cut(i, e), fs, s.lo, s.hi.min(0.45 * fs));
    Some(call::echo(&v, &t.iter().map(|q| q - i as f64 / fs).collect::<Vec<_>>(), s.from, upto, draws, seed, true))
}
/// Can the found delay be the call's own next click? Only if clicks of the call follow at that distance, and where none follows there is nothing.
pub fn next_click(x: &Part, fs: f64, t: &[f64], delay: f64, s: &Set) -> bool {
    let own: Vec<bool> = t.iter().map(|a| t.iter().any(|b| ((b - a) * 1e3 - delay).abs() <= 15.0)).collect();
    if !own.iter().any(|&v| v) { return false; }
    let a = ((t[0] - 2.0).max(0.0) * fs) as usize;
    let b = (((t[t.len() - 1] + 2.5) * fs) as usize).min(x.n);
    let (d, r) = mark::level(x.cut(a, b), fs, s.lo, s.hi);
    let mut l: Vec<f64> = t.iter().zip(&own).filter(|v| !v.1).filter_map(|(v, _)| { let k = ((v - a as f64 / fs + delay / 1e3) * r) as usize; (k + 6 < d.len()).then(|| d[k.saturating_sub(5)..k + 6].iter().copied().fold(f64::MIN, f64::max)) }).collect();
    if l.is_empty() { return true; }
    l.sort_by(f64::total_cmp);
    let n = l.len();
    (l[(n - 1) / 2] + l[n / 2]) / 2.0 < 6.0
}
pub fn look(x: &Part, fs: f64, t: &[f64], s: &Set, seed: u64) -> Option<Look> {
    if t.len() < 3 { return None; }
    let upto = if (x.n as f64) < 20.0 * fs { s.upto.min(700) } else { s.upto };
    let e = one(x, fs, t, s, upto, s.draws, seed)?;
    let control = [-s.shift, s.shift].map(|m| one(x, fs, &t.iter().map(|v| v + m).collect::<Vec<_>>(), s, upto, 300, seed + 7).map(|e| e.p));
    let next = e.p < 0.05 && next_click(x, fs, t, e.delay, s);
    Some(Look { p: e.p, delay: e.delay, over: e.over, limit: e.limit, click: e.click, control, next })
}
#[derive(Clone, Copy, Debug)]
pub struct Gate { pub controls: usize, pub under: usize, pub share: f64, pub pass: bool }
/// A word for every call of ONE collection.
pub fn words(v: &[Option<Look>]) -> (Vec<Word>, Gate) {
    let heard: Vec<usize> = (0..v.len()).filter(|&i| v[i].as_ref().is_some_and(|l| l.click >= 6.0)).collect();
    let c: Vec<f64> = heard.iter().flat_map(|&i| v[i].as_ref().unwrap().control).flatten().collect();
    let under = c.iter().filter(|&&p| p < 0.01).count();
    let share = if c.is_empty() { f64::NAN } else { under as f64 / c.len() as f64 };
    let pass = c.len() >= 50 && share <= 0.02;
    let mut by = heard.clone();
    by.sort_by(|&a, &b| v[a].as_ref().unwrap().p.total_cmp(&v[b].as_ref().unwrap().p));
    let n = by.iter().enumerate().filter(|(k, &i)| v[i].as_ref().unwrap().p <= 0.05 * (k + 1) as f64 / by.len() as f64).map(|q| q.0 + 1).max().unwrap_or(0);
    let mut w: Vec<Word> = v.iter().map(|l| match l { None => Word::TooShort, Some(l) if l.click < 6.0 => Word::NotInSound, _ => if pass { Word::Undecided } else { Word::NoVerdict } }).collect();
    if pass { for &i in &by[..n] { let l = v[i].as_ref().unwrap(); w[i] = if l.delay <= 45.0 { Word::Tail } else if l.next { Word::NextClick } else { Word::Echo }; } }
    (w, Gate { controls: c.len(), under, share, pass })
}
