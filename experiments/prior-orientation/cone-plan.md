# T-3903 · How much of the sign survives an uncertain axis?

27 December 2026 · Post hoc, before computing this extension.
The first [audit](plan.md) found 1,304 eligible windows with both prior
directions. The new question is whether Y's *sign* can be certified
given a fixed yet imperfectly known forward axis. Use the same cases,
before inspecting any resulting sign counts.

Centre a spherical cap on the prefix forward direction (inclination
convention 5.6°), then repeat on the nose without the convention.
Allow the unknown unit axis anywhere in the cap, fixed over the
outcome. Radii 0°, 5°, 10°, 15° and 20° are stress values, not
confidence limits. Report all. At 15° also report omission of each date.

Take the positive-weight sample brackets at both ends of Y with
the existing interpolation rule. Certify a strict common sign if
*every* cross-end bracket difference in normalized acceleration
has this sign in projection on every allowed axis. With a nonzero
difference this requires its angle to the centre to be less than
90° minus the radius, or greater than 90° plus the radius for a
negative result. A zero vector cannot certify. For the zero radius
check the single possible actual Y directly too.

For a witness of ambiguity evaluate the actual interpolated Y at
the centre and both boundary directions in the plane of the centre
and the difference of interpolated normalized accelerations. Use
opposite signs to demonstrate ambiguity. Include only strict signs
beyond 1e−9 degrees in these angular checks. Report undefined cases
(e.g. a missing vector) or degenerate planes. Leave any unresolved
case unresolved. The witness search need not exhaust all directions.
Count positive and negative certificates, witnessed ambiguity and
unresolved cases by tag and pooled. Check synthetic edge cases.
These are conditional bounds on processed measurements. No claim
that a radius holds, or that an animal responds to another.
