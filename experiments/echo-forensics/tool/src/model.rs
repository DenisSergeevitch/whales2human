//! Straight rays: when do the echoes of one whale arrive after its click?
/// Delays in seconds after the direct sound: surface; seabed under the microphone; seabed then surface.
#[derive(Clone, Copy, Debug)]
pub struct Echoes { pub surface: f64, pub seabed: f64, pub seabed_surface: f64 }
/// `z` whale depth, `r` range along the surface, `water` depth of the seabed, `h` height of the microphone over it, `c` speed of sound.
pub fn echoes(z: f64, r: f64, water: f64, h: f64, c: f64) -> Echoes {
    let m = water - h;
    let d = |v: f64| (r * r + v * v).sqrt();
    let direct = d(m - z);
    Echoes { surface: (d(m + z) - direct) / c, seabed: (d(2.0 * water - m - z) - direct) / c, seabed_surface: (d(2.0 * water - z + m) - direct) / c }
}
/// Longest surface delay the water allows: whale at the microphone's depth or below, straight overhead path.
pub fn longest_surface(water: f64, h: f64, c: f64) -> f64 { 2.0 * (water - h) / c }
