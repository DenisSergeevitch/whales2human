# Added after inspecting the matches and fitted contrasts

27 December 2026. The plan and first scores stand. We have seen the
direction disagreements and the +0.02019 current-table coefficient after
the day filter. This **post hoc** calculation asks how far the pooled
point estimate could change if only the assignment of pace were wrong.
It does not test the original decision again.

Fix exactly the literal same-number depth rows after the day exclusions.
Keep the responses outside AMAR384 fixed. Inside each AMAR384 recording
allow every injection of those rows into that file's old available
paces, one use per pace row, even where a bearing would argue against it.
Keep class, depth, band, day and weight of each row unchanged. Also give
the narrower range permitting only permutations of the paces initially
assigned to retained rows. Enumerate the same bounds at that recorder
alone after refitting the nuisance coefficients. Compare with ±0.10,
without a significance test.

Use the original centered regression. Residualize the up indicator on
all other columns after demeaning within day. Divide the resulting
weights by their inner product with the original indicator. Their scalar
product with log paces must recover the literal fit to 1e−7. Pad each
file's weights with zeros for unused old paces. Sort weights in the same
or opposite order to the log paces for maximum or minimum. Check using
a separate linear assignment algorithm and refit extremizing responses.
Stop if either endpoint differs by more than 1e−7. Report the number of
files with real freedom of assignment and the largest contribution to
the width. A zero-weight row can still free a pace for another row.

These are finite sensitivity ranges for a fixed roster, not confidence
intervals or validated track links. We cannot recover missing paces,
recreate split tracks or prove a physical match. None of these checks
uses independent observations.
