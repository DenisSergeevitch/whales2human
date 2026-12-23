## Challenges after seeing the midpoint scores

On 97 cases the midpoint after fast openings saved .013556 m/s
against B alone, but directed-pair rotations averaged .072688
error against .072765 observed. The planned test fails. The
descent-stratified rotations averaged .072985 and only 13 cases
could change labels. The single fast 078a to 078c opening near the
surface accounted for most of the gain. Retain all planned scores.

- For the frozen midpoint, enumerate the full product of nonzero
  rotations within mixed groups and report the count no worse.
  Check the largest possible advantage over each rotation mean
  for any common fraction in [0,1]. Use every kink from every row
  since slow rows may get the cue. No fraction is a new forecast.
- On the same targets, predict the midpoint whenever prior B
  downward speed is at least 0.9 m/s regardless of clicks.
  Separately cap all forecast rises by B depth at the last sample
  available at click five divided by 5 s. This holds depth fixed
  over the half-second gap and assumes a zero surface. It is a
  sensitivity check because tag pressure can have an offset.
  Print scores and inspect the single March 19 fast case.
