pub mod count;
pub mod model;
pub mod reflect;
pub mod signal;
pub mod track;
pub mod water;
pub mod call;

#[cfg(test)]
mod tests {
    use super::*;
    fn row(from: f64, gap: f64, n: usize, seed: u64) -> Vec<f64> {
        // slow random wander of the gap, own generator so the test needs nothing else
        let (mut s, mut t, mut g) = (seed, from, gap);
        (0..n).map(|_| { s = s.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407); let u = (s >> 40) as f64 / 16777216.0 - 0.5; g *= (0.08 * u + 0.05 * (gap / g).ln()).exp(); t += g; t }).collect()
    }
    fn whales(rows: &[Vec<f64>]) -> usize {
        let mut v: Vec<(f64, f64)> = rows.iter().enumerate().flat_map(|(i, r)| r.iter().map(move |&t| (t, 20.0 + i as f64))).collect();
        v.sort_by(|a, b| a.0.total_cmp(&b.0));
        let (t, a): (Vec<f64>, Vec<f64>) = v.into_iter().unzip();
        let r = count::rows(&t, &a, &count::Settings::default());
        count::at_once(&t, &r, 4.0)
    }
    #[test] fn one_whale() { assert_eq!(whales(&[row(0.0, 0.8, 70, 1)]), 1); }
    #[test] fn echo_is_not_a_whale() { let a = row(0.0, 0.8, 70, 1); let e = a.iter().map(|t| t + 0.31 + 4e-4 * t).collect(); assert_eq!(whales(&[a, e]), 1); }
    #[test] fn two_whales() { assert_eq!(whales(&[row(0.0, 0.8, 70, 1), row(0.3, 0.95, 60, 9)]), 2); }
    #[test] fn silence() { assert_eq!(whales(&[]), 0); }
    #[test] fn overhead_whale() { let e = model::echoes(500.0, 0.0, 880.0, 10.0, 1490.0); assert!((e.surface - 1000.0 / 1490.0).abs() < 1e-9 && (e.seabed - 20.0 / 1490.0).abs() < 1e-9 && (e.seabed_surface - (2.0 * 880.0 - 500.0 + 870.0 - 370.0) / 1490.0).abs() < 1e-9); }
    #[test] fn pulse_is_found() {
        let fs = 10000.0;
        let mut x = vec![0f32; 20000];
        let mut s = 1u64;
        for v in x.iter_mut() { s = s.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407); *v = ((s >> 40) as f32 / 16777216.0 - 0.5) * 0.01; }
        for i in [8000, 12000] { x[i] += 1.0; x[i + 1] -= 0.8; x[i + 43] += 0.5; x[i + 44] -= 0.4; }
        let p = signal::pulse(&x, fs, &[0.8, 1.2], 1500.0, 4800.0);
        let k = (30..56).max_by(|&a, &b| p[a].total_cmp(&p[b])).unwrap();
        assert_eq!(k, 43);
        assert_eq!(signal::clicks(&x, fs, 1800.0, 4800.0, 20.0, 0.02).len(), 2);
    }

    #[test]
    fn noise_curve_is_taken_out() {
        let e = crate::signal::flat(10000.0, 1500.0, 4800.0);
        assert!(e[87] > 1.3 * e[43], "the hump at 8.7 ms is what the correction is for");
        let mut s = 7u64;
        let x: Vec<f32> = (0..600000).map(|_| { s ^= s << 13; s ^= s >> 7; s ^= s << 17; (s >> 40) as f32 / 8388608.0 - 1.0 }).collect();
        let at: Vec<f64> = (0..1400).map(|i| 0.7 + i as f64 * 0.041).collect();
        let c = crate::signal::pulse(&x, 10000.0, &at, 1500.0, 4800.0);
        for i in 30..150 { assert!((c[i] / e[i] - 1.0).abs() < 0.12, "{i}: {}", c[i] / e[i]); }
    }

    #[test]
    fn echo_and_click_told_apart() {
        let a = row(0.0, 0.8, 70, 1);
        let mut v: Vec<(f64, f64, bool)> = a.iter().map(|&t| (t, 25.0, false)).chain(a.iter().map(|&t| (t + 0.31 + 4e-4 * t, 20.0, true))).chain(row(0.3, 0.95, 60, 9).iter().map(|&t| (t, 23.0, false))).collect();
        v.sort_by(|a, b| a.0.total_cmp(&b.0));
        let (t, l): (Vec<f64>, Vec<f64>) = v.iter().map(|q| (q.0, q.1)).unzip();
        let (r, _) = reflect::judge(&t, &l, &count::Settings::default(), &reflect::Judge::default());
        let c = |k, e| r.iter().zip(&v).filter(|(x, y)| x.kind == k && y.2 == e).count();
        assert!(c(reflect::Kind::Echo, true) >= 60, "{}", c(reflect::Kind::Echo, true));
        assert!(c(reflect::Kind::Echo, false) <= 3, "{}", c(reflect::Kind::Echo, false));
    }
    #[test]
    fn machine_is_flagged() {
        let q = |t: &[f64]| count::rows(t, &vec![20.0; t.len()], &count::Settings::default()).iter().any(|r| reflect::machine(t, r));
        assert!(q(&(0..60).map(|i| i as f64).collect::<Vec<_>>()));
        assert!(!q(&row(0.0, 0.8, 70, 1)));
    }
    #[test]
    fn place_comes_back() {
        for (z, r) in [(220.0, 800.0), (600.0, 500.0), (450.0, 2500.0)] {
            let e = model::echoes(z, r, 880.0, 15.0, 1490.0);
            assert!(reflect::locate(e.surface, e.seabed, 880.0, 15.0, 1490.0, false).iter().any(|q| (q.0 - z).abs() < 2.0 && (q.1 - r).abs() < 10.0));
            assert!(reflect::locate(e.seabed_surface, e.seabed, 880.0, 15.0, 1490.0, true).iter().any(|q| (q.0 - z).abs() < 2.0 && (q.1 - r).abs() < 10.0));
        }
        let p = reflect::paths(0.3, 880.0, 10.0, 1490.0, 20000.0);
        assert!((p.least_depth - 223.5).abs() < 0.1 && p.seabed_range.is_some());
        assert!(reflect::paths(0.03, 880.0, 10.0, 1490.0, 20000.0).seabed_range.is_none());
    }

    #[test]
    fn slope_model_agrees_with_the_flat_one() {
        let (w, b) = (water::Water::even(1490.0), track::Seabed::default());
        let ray = water::Rays::new(&w, 900.0, 3000.0);
        for (z, r) in [(220.0, 800.0), (600.0, 500.0), (450.0, 2500.0)] {
            let (e, d) = (model::echoes(z, r, 880.0, 15.0, 1490.0), track::delays(&b, &ray, 0, &[(z, r)], 880.0, &[15.0])[0][0]);
            assert!((e.surface - d[0] as f64).abs() < 1e-6 && (e.seabed - d[1] as f64).abs() < 3e-5 && (e.seabed_surface - d[2] as f64).abs() < 1e-3, "{e:?} {d:?}");
        }
    }
    #[test]
    fn bent_rays_match_known_cases() {
        // same speed everywhere, given as a profile: straight lines
        let ray = water::Rays::new(&water::Water(vec![(0.0, 1500.0), (1.0, 1500.0), (3000.0, 1500.0001)]), 2000.0, 8000.0);
        for (a, b, r) in [(300.0f64, 1500.0f64, 700.0f64), (650.0, 1530.0, 4300.0), (900.0, 910.0, 2500.0)] {
            assert!((ray.direct(a, b, r) - r.hypot(a - b) / 1500.0).abs() < 3e-4, "{a} {b} {r}");
            assert!((ray.surface(a, b, r) - r.hypot(a + b) / 1500.0).abs() < 3e-4);
        }
        // speed rising evenly by g: time = acosh(1 + g^2 (r^2 + dz^2) / (2 c1 c2)) / g
        let g = 0.05;
        let ray = water::Rays::new(&water::Water((0..=60).map(|i| (i as f64 * 50.0, 1450.0 + g * i as f64 * 50.0)).collect()), 2000.0, 8000.0);
        for (a, b, r) in [(300.0f64, 1500.0f64, 700.0f64), (650.0, 1530.0, 3000.0)] {
            let (c1, c2) = (1450.0 + g * a, 1450.0 + g * b);
            let t = (1.0 + g * g * (r * r + (b - a) * (b - a)) / (2.0 * c1 * c2)).acosh() / g;
            assert!((ray.direct(a, b, r) - t).abs() < 4e-4, "{} {t}", ray.direct(a, b, r));
        }
    }
    #[test]
    fn depth_of_a_tag() { let w = water::Water(vec![(0.0, 1540.0), (500.0, 1500.0), (1500.0, 1490.0)]); for z in [5.0, 80.0, 900.0] { assert!((w.depth_of(2.0 * w.up(z)) - z).abs() < 0.1); } }
    #[test]
    fn track_comes_back() {
        let o: Vec<track::Moment> = (0..15).map(|i| { let (t, z, r) = (20.0 * i as f64, 300.0 + 20.0 * i as f64, 900.0 - 10.0 * i as f64); let e = model::echoes(z, r, 880.0, 14.0, 1490.0); track::Moment::new(t, e.surface, e.seabed) }).collect();
        let s = track::Set { far: 3000.0, ..Default::default() };
        let run = |o: &[track::Moment]| track::solve(o, &track::Seabed::default(), &water::Water::even(1490.0), &s);
        let a = run(&o);
        assert!(a.surface > 0.9);
        for (i, z) in a.z.iter().enumerate() { let v = 300.0 + 20.0 * i as f64; assert!(z[0] - 10.0 < v && v < z[2] + 10.0, "{i} {z:?}"); }
        // the arrival angle, told, makes the answer narrower and keeps the truth
        let only: Vec<track::Moment> = o.iter().map(|m| track::Moment { bounce: f64::NAN, ..*m }).collect();
        let told: Vec<track::Moment> = only.iter().enumerate().map(|(i, m)| { let (z, r) = (300.0 + 20.0 * i as f64, 900.0 - 10.0 * i as f64); track::Moment { angle: (((866.0 - z) / r).atan().to_degrees(), 1.0), ..*m } }).collect();
        let (b, c) = (run(&only), run(&told));
        assert!(c.z[7][2] - c.z[7][0] < 0.5 * (b.z[7][2] - b.z[7][0]), "{:?} {:?}", b.z[7], c.z[7]);
        assert!(c.z[7][0] - 10.0 < 440.0 && 440.0 < c.z[7][2] + 10.0);
    }
    #[test]
    fn echo_of_one_call() {
        let mut g = 7u64;
        let mut noise = || { g ^= g << 13; g ^= g >> 7; g ^= g << 17; (g >> 11) as f32 / (1u64 << 53) as f32 - 0.5 };
        let mut x: Vec<f32> = (0..96_000).map(|_| 0.01 * noise()).collect();
        let at = [0.5, 0.62, 0.79, 0.88, 1.03];
        let clean = x.clone();
        for t in at { for (d, a) in [(0.0, 0.5f32), (0.233, 0.05)] { let i = ((t + d) * 48_000.0) as usize; for j in 0..48 { x[i + j] += a * (j as f32 * 1.3).sin(); } } }
        let e = call::echo(&call::envelope(&x, 48_000.0, 2000.0, 20_000.0), &at, 16, 600, 300, 1, false);
        assert!(e.p < 0.01 && (e.delay - 233.0).abs() < 3.0, "{} {}", e.p, e.delay);
        let e = call::echo(&call::envelope(&clean, 48_000.0, 2000.0, 20_000.0), &at, 16, 600, 300, 1, false);
        assert!(e.p > 0.01);
    }
    #[test]
    fn calls_of_one_whale_are_linked() {
        let mut g = 99u64;
        let mut r = || { g ^= g << 13; g ^= g >> 7; g ^= g << 17; (g >> 11) as f32 / (1u64 << 53) as f32 };
        let noise: Vec<(f64, Vec<f32>)> = (0..10).map(|i| (4.0 * i as f64, (0..800).map(|_| 10.0 * r()).collect())).collect();
        let mut v = noise.clone();
        for (i, c) in v.iter_mut().enumerate() { c.1[200 + 8 * i] = 11.0; }
        let (p, d) = call::follow(&v, &[12.0; 10], 3.4, 200, 3);
        assert!(p < 0.02, "{p}");
        assert!(d.iter().enumerate().filter(|(i, q)| q.0.abs_diff(200 + 8 * i) <= 3).count() >= 8, "{d:?}");
        assert!(call::follow(&noise, &[12.0; 10], 3.4, 200, 3).0 > 0.02);
    }
    #[test]
    fn next_click_is_no_echo() {
        let (mut g, mut t) = (5u64, 0.5);
        let mut r = || { g ^= g << 13; g ^= g >> 7; g ^= g << 17; (g >> 11) as f64 / (1u64 << 53) as f64 };
        let mut e: Vec<f32> = (0..40_000).map(|_| 3.0 * r() as f32).collect();
        let mut at = vec![];
        while t < 38.0 { let i = (t * 1e3) as usize; e[i] = 30.0; e[i + 210] = 14.0; at.push(t); t += 0.8; }
        // every second click is told, the next one is a trap 800 ms later
        let told: Vec<f64> = at.iter().step_by(2).copied().collect();
let (x, y) = (call::echo(&e, &told, 40, 1200, 200, 1, false), call::echo(&e, &told, 40, 1200, 200, 1, true));
        assert!((x.delay - 800.0).abs() < 3.0, "{}", x.delay);
        assert!((y.delay - 210.0).abs() < 2.0, "{}", y.delay);
    }
}
