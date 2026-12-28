use echo_forensics::{call, count, model, reflect, signal, track, water};
use rayon::prelude::*;
use std::io::{BufRead, Write};
type Res<T> = Result<T, Box<dyn std::error::Error>>;
const HELP: &str = "echo-forensics clicks SOUND [lo hi min_dB]            t,level,sharp for every click
echo-forensics size SOUND < rows of click times          one line of 200 values (0 to 20 ms) for each row
echo-forensics count [key=value ...] < 'id t level' rows  id, whales at once, rows, delays
echo-forensics verdict [key=value ...] < 'id t level' rows  id t kind P delay click-it-echoes (click, echo, loose; machine for a clockwork row)
echo-forensics lines SOUND [most] < rows of click times   echo lines in the sound: strength:delay ms:drift ms/s, then the control before the clicks
echo-forensics paths DELAY_MS WATER HEIGHT [SPEED FAR]    what one echo delay can and cannot be
echo-forensics locate LINE_MS BOUNCE_MS WATER HEIGHT [SPEED]  depth and range from a line and the short seabed bounce
echo-forensics track depth=M [seabed=FILE] [water=FILE | speed=M_S] [far=M] [height=LO-HI] [late=CHANCE] [shared=SHARE] < 't line_ms bounce_ms [angle=DEG:ERR] [echo_angle=DEG:ERR] [range=M:ERR] [depth=M:ERR]'
                                                          where the whale can have been (- = not known). depth: of the microphone's seabed. seabed: rows of distance and depths by direction. water: rows of depth and speed of sound
echo-forensics tag [water=FILE | speed=M_S] < delays ms     depth of a recorder that rides on the CALLING whale. If another whale calls it is only a least depth for both whales
echo-forensics call SOUND [from=MS upto=MS lo=HZ hi=HZ draws=N shift=S curve=1 steady=1] < 'id t1 t2 ...'  id p delay_ms strength_db limit_db click_db: has this call an echo of its own? shift = control: look away from the call
echo-forensics follow [rate=MS_PER_S gap=S draws=N] < rows of `call ... curve=1` with the time in seconds put in front   group p, then for each call t id delay_ms share_of_limit: calls of ONE whale, linked by how fast it can move
echo-forensics model DEPTH RANGE WATER HEIGHT [SPEED]      echo delays in ms";

/// Streams mono blocks: (first sample, samples)
fn read(path: &str) -> Res<(f64, Vec<f32>)> {
    if path.ends_with(".flac") {
        let mut r = claxon::FlacReader::open(path)?;
        let i = r.streaminfo();
        let (c, k) = (i.channels as usize, 1.0 / (1i64 << (i.bits_per_sample - 1)) as f32);
        let x = r.samples().step_by(c).map(|v| v.map(|v| v as f32 * k)).collect::<Result<_, _>>()?;
        Ok((i.sample_rate as f64, x))
    } else {
        let mut r = hound::WavReader::open(path)?;
        let i = r.spec();
        let c = i.channels as usize;
        let x = if i.sample_format == hound::SampleFormat::Float { r.samples::<f32>().step_by(c).collect::<Result<_, _>>()? }
            else { let k = 1.0 / (1i64 << (i.bits_per_sample - 1)) as f32; r.samples::<i32>().step_by(c).map(|v| v.map(|v| v as f32 * k)).collect::<Result<_, _>>()? };
        Ok((i.sample_rate as f64, x))
    }
}
/// 5 minute pieces with 3 s of real sound on both sides
fn pieces(n: usize, fs: f64) -> Vec<(usize, usize, usize, usize)> {
    let (b, p) = ((300.0 * fs) as usize, (3.0 * fs) as usize);
    (0..n.div_ceil(b)).map(|i| (i * b, ((i + 1) * b).min(n), (i * b).saturating_sub(p), ((i + 1) * b + p).min(n))).collect()
}
/// 'id t level' rows from standard input, by id
fn groups() -> Res<Vec<(String, Vec<f64>, Vec<f64>)>> {
    let mut g: Vec<(String, Vec<f64>, Vec<f64>)> = vec![];
    for l in std::io::stdin().lock().lines() {
        let l = l?;
        let mut w = l.split_whitespace();
        let (Some(i), Some(t), Some(v)) = (w.next(), w.next(), w.next()) else { continue };
        if g.last().map(|q| q.0 != i).unwrap_or(true) { g.push((i.into(), vec![], vec![])); }
        let q = g.last_mut().unwrap();
        q.1.push(t.parse()?);
        q.2.push(v.parse()?);
    }
    Ok(g)
}
/// key=value words
fn options(a: &[String]) -> Res<std::collections::HashMap<String, String>> { a.iter().map(|v| v.split_once('=').map(|(k, v)| (k.into(), v.into())).ok_or_else(|| format!("expected key=value, got {v}").into())).collect() }
fn known(o: &std::collections::HashMap<String, String>, k: &[&str]) -> Res<()> { match o.keys().find(|x| !k.contains(&x.as_str())) { Some(x) => Err(format!("unknown setting {x}; known: {}", k.join(" ")).into()), None => Ok(()) } }
fn profile(o: &std::collections::HashMap<String, String>) -> Res<water::Water> {
    Ok(match (o.get("water"), o.get("speed")) { (Some(f), _) => water::Water::parse(&std::fs::read_to_string(f)?)?, (_, Some(c)) => water::Water::even(c.parse()?), _ => water::Water::even(1500.0) })
}
fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let num = |i: usize, d: f64| a.get(i).and_then(|v| v.parse().ok()).unwrap_or(d);
    let mut out = std::io::BufWriter::new(std::io::stdout().lock());
    match a.first().map(|s| s.as_str()) {
        Some("clicks") if a.len() > 1 => {
            let (fs, x) = read(&a[1])?;
            let (lo, hi, min) = (num(2, 1800.0), num(3, 4800.0), num(4, 11.0));
            let r: Vec<Vec<signal::Click>> = pieces(x.len(), fs).par_iter().map(|&(s, e, u, v)| {
                let off = u as f64 / fs;
                signal::clicks(&x[u..v], fs, lo, hi, min, 0.02).into_iter().map(|c| signal::Click { t: c.t + off, ..c }).filter(|c| c.t >= s as f64 / fs && c.t < e as f64 / fs).collect()
            }).collect();
            for c in r.iter().flatten() { writeln!(out, "{:.4},{:.2},{:.3}", c.t, c.level, c.sharp)?; }
        }
        Some("size") if a.len() > 1 => {
            let (fs, x) = read(&a[1])?;
            let rows: Vec<Vec<f64>> = std::io::stdin().lock().lines().map(|l| Ok(l?.split_whitespace().map(|v| v.parse()).collect::<Result<_, _>>()?)).collect::<Res<_>>()?;
            let r: Vec<Vec<f64>> = rows.par_iter().map(|at| {
                if at.is_empty() { return vec![0.0; 200]; }
                let u = ((at[0] - 0.3).max(0.0) * fs) as usize;
                let v = (((at[at.len() - 1] + 0.4) * fs) as usize).min(x.len());
                if u >= v { return vec![0.0; 200]; }
                let off = u as f64 / fs;
                signal::pulse(&x[u..v], fs, &at.iter().map(|t| t - off).collect::<Vec<_>>(), 1500.0, 4800.0)
            }).collect();
            let even = if a.get(2).map(|v| v == "flat").unwrap_or(false) { signal::flat(fs, 1500.0, 4800.0) } else { vec![1.0; 200] };
            for l in r { let l: Vec<f64> = l.iter().zip(&even).map(|(v, e)| v / e.max(1e-9)).collect(); writeln!(out, "{}", l.iter().map(|v| format!("{v:.5}")).collect::<Vec<_>>().join(","))?; }
        }
        Some("count") => {
            let mut s = count::Settings::default();
            let mut edge = 2.0;
            for kv in &a[1..] {
                let (k, v) = kv.split_once('=').ok_or("key=value")?;
                let v: f64 = v.parse()?;
                match k { "gmin" => s.gap.0 = v, "gmax" => s.gap.1 = v, "wander" => s.wander = v, "loud" => s.loud = v, "lost" => s.lost = v, "score" => s.score = v, "least" => s.least = v as usize, "echo" => s.echo = v, "tol" => s.tol = v, "copy" => s.copy = v, "edge" => edge = v, _ => return Err(format!("unknown {k}").into()) }
            }
            let g = groups()?;
            let r: Vec<String> = g.par_iter().map(|(i, t, v)| {
                let r = count::rows(t, v, &s);
                let n = count::at_once(t, &r, edge);
                let d: Vec<String> = r.iter().map(|q| format!("{}:{}:{:.1}:{:.4}:{:.2}:{:.2}:{}", q.family, q.idx.len(), q.score, q.delay, t[q.idx[0]], t[*q.idx.last().unwrap()], q.idx.iter().map(|i| i.to_string()).collect::<Vec<_>>().join("+"))).collect();
                format!("{i} {n} {}", if d.is_empty() { "-".into() } else { d.join(";") })
            }).collect();
            for l in r { writeln!(out, "{l}")?; }
        }
        Some("verdict") => {
            let (s, mut j) = (count::Settings::default(), reflect::Judge::default());
            for kv in &a[1..] {
                let (k, v) = kv.split_once('=').ok_or("key=value")?;
                let v: f64 = v.parse()?;
                match k { "from" => j.from = v, "upto" => j.upto = v, "tol" => j.tol = v, "hits" => j.hits = v as usize, "times" => j.times = v, "sure" => j.sure = v, "louder" => j.louder = v, "piece" => j.piece = v, "share" => j.share = v, "free" => j.free = v > 0.0, _ => return Err(format!("unknown {k}").into()) }
            }
            let g = groups()?;
            let r: Vec<String> = g.par_iter().map(|(i, t, v)| {
                let (w, rows) = reflect::judge(t, v, &s, &j);
                let mut m = vec![false; t.len()];
                for r in &rows { if reflect::machine(t, r) { for &q in &r.idx { m[q] = true; } } }
                w.iter().enumerate().map(|(k, q)| {
                    let n = if m[k] { "machine" } else { match q.kind { reflect::Kind::Click => "click", reflect::Kind::Echo => "echo", reflect::Kind::Loose => "loose" } };
                    if q.kind == reflect::Kind::Echo { format!("{i} {:.4} {n} {:.2} {:.4} {:.4}\n", t[k], q.p, q.delay, t[q.of]) } else { format!("{i} {:.4} {n} {:.2} - -\n", t[k], q.p) }
                }).collect()
            }).collect();
            for l in r { write!(out, "{l}")?; }
        }
        Some("lines") if a.len() > 1 => {
            let (fs, x) = read(&a[1])?;
            let most = num(2, 2.0) as usize;
            let r: Vec<Vec<f64>> = std::io::stdin().lock().lines().map(|l| Ok(l?.split_whitespace().map(|v| v.parse()).collect::<Result<_, _>>()?)).collect::<Res<_>>()?;
            let o: Vec<String> = r.par_iter().map(|at| {
                if at.len() < 5 { return "-".into(); }
                let (u, v) = (((at[0] - 3.0).max(0.0) * fs) as usize, (((at[at.len() - 1] + 3.0) * fs) as usize).min(x.len()));
                if u >= v { return "-".into(); }
                let l = reflect::per_ms(&x[u..v], fs, 1800.0, 4800.0);
                let f = |s: f64| reflect::lines(&l, u as f64 / fs, at, at, s, 0.03, 1.25, most).iter().map(|q| format!("{:.2}:{:.0}:{:.1}", q.strength, q.delay * 1e3, q.drift)).collect::<Vec<_>>().join(" ");
                format!("{} | {}", f(1.0), f(-1.0))
            }).collect();
            for l in o { writeln!(out, "{l}")?; }
        }
        Some("paths") if a.len() > 3 => {
            let (d, w, h, c, far) = (num(1, 0.0) / 1e3, num(2, 0.0), num(3, 10.0), num(4, 1490.0), num(5, 20000.0));
            let p = reflect::paths(d, w, h, c, far);
            if p.surface_possible { writeln!(out, "surface: possible, the whale is then at least {:.0} m deep", p.least_depth)?; } else { writeln!(out, "surface: impossible, the water is too shallow for this delay")?; }
            match p.seabed_range { Some((a, b)) => writeln!(out, "seabed then surface: possible at ANY depth, {:.1} to {:.1} km away. The least depth is not safe.", a / 1e3, b / 1e3)?, None => writeln!(out, "seabed then surface: impossible within {:.0} km{}", far / 1e3, if d < p.earliest_seabed { ", too early. The least depth is safe." } else { "." })? }
        }
        Some("locate") if a.len() > 4 => {
            for (n, late) in [("surface", false), ("seabed then surface", true)] {
                let r = reflect::locate(num(1, 0.0) / 1e3, num(2, 0.0) / 1e3, num(3, 0.0), num(4, 10.0), num(5, 1490.0), late);
                writeln!(out, "if the line is {n}: {}", if r.is_empty() { "no place fits".into() } else { r.iter().map(|q| format!("{:.0} m deep, {:.0} m away", q.0, q.1)).collect::<Vec<_>>().join(" or ") })?;
            }
        }
        Some("track") => {
            let o = options(&a[1..])?;
            let g = |k: &str, d: f64| -> Res<f64> { o.get(k).map(|v| v.parse::<f64>().map_err(|_| format!("bad {k}: {v}").into())).unwrap_or(Ok(d)) };
            known(&o, &["depth", "seabed", "water", "speed", "far", "height", "late", "shared", "line", "bounce", "deep"])?;
            if !o.contains_key("depth") { return Err("track needs depth=M, the depth of the seabed under the microphone".into()); }
            let b = match o.get("seabed") { Some(f) => track::Seabed::parse(&std::fs::read_to_string(f)?)?, None => track::Seabed::default() };
            let w = profile(&o)?;
            let mut s = track::Set { water: g("depth", 0.0)?, far: g("far", 8000.0)?, late: g("late", 0.5)?, line: g("line", 8.0)? / 1e3, bounce: g("bounce", 0.55)? / 1e3, deep: g("deep", 1700.0)?, ..Default::default() };
            s.shared = g("shared", if w.0.len() > 1 { 0.03 } else { 0.08 })?;
            if let Some(h) = o.get("height") { let (x, y) = h.split_once('-').unwrap_or((h, h)); let (x, y): (f64, f64) = (x.parse()?, y.parse()?); s.heights = (0..=((y - x).max(0.0) as usize)).map(|i| x + i as f64).collect(); }
            let mut v = vec![];
            for l in std::io::stdin().lock().lines() {
                let l = l?;
                let mut q = l.split_whitespace();
                let Some(t) = q.next() else { continue };
                let mut ms = || -> Res<f64> { match q.next() { None | Some("-") => Ok(f64::NAN), Some(x) => Ok(x.parse::<f64>().map_err(|_| format!("bad row: {l}"))? / 1e3) } };
                let mut m = track::Moment::new(t.parse().map_err(|_| format!("bad row: {l}"))?, ms()?, ms()?);
                for x in q {
                    let e = || format!("bad row: {l}");
                    let (k, x) = x.split_once('=').ok_or_else(e)?;
                    let (x, y) = x.split_once(':').ok_or_else(e)?;
                    let x: (f64, f64) = (x.parse().map_err(|_| e())?, y.parse().map_err(|_| e())?);
                    if !(x.1 > 0.0) { return Err(e().into()); }
                    match k { "angle" => m.angle = x, "echo_angle" => m.echo_angle = x, "range" => m.range = x, "depth" => m.depth = x, _ => return Err(e().into()) }
                }
                v.push(m);
            }
            if v.is_empty() { return Err("no rows".into()); }
            if v.windows(2).any(|w| w[1].t <= w[0].t) { return Err("times must rise".into()); }
            let r = track::solve(&v, &b, &w, &s);
            if !r.fit.is_finite() { return Err("nothing fits: check the depth of the microphone, far= and the given constraints".into()); }
            let f = |v: &[f64]| v.iter().map(|x| format!("{x:.3}")).collect::<Vec<_>>().join(",");
            writeln!(out, "# surface {:.3} fit {:.2} direction {} height {}", r.surface, r.fit, f(&r.az), f(&r.heights))?;
            writeln!(out, "# t depth 5% 50% 95% distance 5% 50% 95% angle 5% 50% 95% echo_angle 5% 50% 95% | limits: depth lo hi distance lo hi angle lo hi echo_angle lo hi")?;
            for (i, m) in v.iter().enumerate() { writeln!(out, "{} {}", m.t, [r.z[i], r.r[i], r.angle[i], r.echo_angle[i]].iter().flatten().chain(r.limits[i].iter().flatten()).map(|x| format!("{x:.1}")).collect::<Vec<_>>().join(" "))?; }
        }
        Some("tag") => {
            let o = options(&a[1..])?;
            known(&o, &["water", "speed"])?;
            let w = profile(&o)?;
            for l in std::io::stdin().lock().lines() { let l = l?; if l.trim().is_empty() { continue; } let d: f64 = l.trim().parse().map_err(|_| format!("bad delay: {l}"))?; writeln!(out, "{d} {:.1}", w.depth_of(d / 1e3))?; }
        }
        Some("call") if a.len() > 1 => {
            let o = options(&a[2..])?;
            known(&o, &["from", "upto", "lo", "hi", "draws", "shift", "curve", "steady"])?;
            let g = |k: &str, d: f64| -> Res<f64> { o.get(k).map(|v| v.parse::<f64>().map_err(|_| format!("bad {k}: {v}").into())).unwrap_or(Ok(d)) };
            let (from, upto, lo, hi, draws, shift) = (g("from", 16.0)? as usize, g("upto", 1200.0)? as usize, g("lo", 2000.0)?, g("hi", 20000.0)?, g("draws", 1000.0)? as usize, g("shift", 0.0)?);
            if from < 7 || upto <= from + 100 || draws < 100 { return Err("call: from 7 ms or more, upto 100 ms above from, draws 100 or more".into()); }
            let steady = o.contains_key("steady");
            let (fs, x) = read(&a[1])?;
            let end = x.len() as f64 / fs;
            let rows: Vec<(String, Vec<f64>)> = std::io::stdin().lock().lines().filter_map(|l| { let l = l.ok()?; let mut w = l.split_whitespace(); let i = w.next()?.to_string(); Some((i, w.filter_map(|v| v.parse().ok()).collect::<Vec<f64>>())) }).collect();
            let r: Vec<String> = rows.par_iter().enumerate().map(|(n, (id, t))| {
                if t.len() < 3 { return format!("{id} - - - - -"); }
                let q: Vec<f64> = t.iter().map(|v| v + shift).collect();
                let (s, e) = ((q[0] - 3.0).max(0.0), (q[q.len() - 1] + upto as f64 / 1e3 + 3.0).min(end));
                if q[0] < 0.05 || q[q.len() - 1] + from as f64 / 1e3 + 0.1 > end { return format!("{id} - - - - -"); }
                let i = (s * fs) as usize;
                let v = call::envelope(&x[i..(e * fs) as usize], fs, lo, hi);
                let s = i as f64 / fs;
                let z = call::echo(&v, &q.iter().map(|t| t - s).collect::<Vec<_>>(), from, upto, draws, 1_000_003 * (n as u64 + 1), steady);
                let mut o2 = format!("{id} {:.5} {:.0} {:.1} {:.1} {:.1}", z.p, z.delay, z.over, z.limit, z.click);
                if o.contains_key("curve") { o2 += &format!(" {from}"); for c in call::strength(&v, &q.iter().map(|t| t - s).collect::<Vec<_>>(), from, upto, steady) { o2 += &format!(" {c:.1}"); } }
                o2
            }).collect();
            for l in r { writeln!(out, "{l}")?; }
        }
        Some("follow") => {
            let o = options(&a[1..])?;
            known(&o, &["rate", "gap", "draws"])?;
            let g = |k: &str, d: f64| -> Res<f64> { o.get(k).map(|v| v.parse::<f64>().map_err(|_| format!("bad {k}: {v}").into())).unwrap_or(Ok(d)) };
            let (rate, gap, draws) = (g("rate", 3.4)?, g("gap", 60.0)?, g("draws", 500.0)? as usize);
            let mut v: Vec<(f64, String, f64, usize, Vec<f32>)> = vec![];
            for l in std::io::stdin().lock().lines() {
                let l = l?;
                let w: Vec<&str> = l.split_whitespace().collect();
                if w.len() < 21 || w[2] == "-" { continue; }
                v.push((w[0].parse()?, w[1].into(), w[5].parse()?, w[7].parse()?, w[8..].iter().map(|x| x.parse()).collect::<Result<_, _>>()?));
            }
            v.sort_by(|a, b| a.0.total_cmp(&b.0));
            let mut s = 0;
            while s < v.len() {
                let mut e = s + 1;
                while e < v.len() && v[e].0 - v[e - 1].0 <= gap && v[e].4.len() == v[s].4.len() { e += 1; }
                if e - s > 1 {
                    let q: Vec<(f64, Vec<f32>)> = v[s..e].iter().map(|x| (x.0, x.4.clone())).collect();
                    let (p, d) = call::follow(&q, &v[s..e].iter().map(|x| x.2).collect::<Vec<_>>(), rate, draws, 77 + s as u64);
                    writeln!(out, "# group {} calls p {p:.4}", e - s)?;
                    for (x, d) in v[s..e].iter().zip(&d) { writeln!(out, "{} {} {} {:.2} {p:.4}", x.0, x.1, d.0 + x.3, d.1)?; }
                }
                s = e;
            }
        }
        Some("model") if a.len() > 4 => {
            let e = model::echoes(num(1, 0.0), num(2, 0.0), num(3, 0.0), num(4, 10.0), num(5, 1490.0));
            writeln!(out, "surface {:.1} ms, seabed {:.2} ms, seabed then surface {:.1} ms", e.surface * 1e3, e.seabed * 1e3, e.seabed_surface * 1e3)?;
        }
        _ => writeln!(out, "{HELP}")?,
    }
    Ok(())
}
