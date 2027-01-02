# Post hoc separation of time selection from boundary placement

Local supplement to tagprefix (9db36540a). The earlier tables score
leading and boundary pairs on the same eligible 133 seconds, but
rank each shortlist separately. The six boundary hits per channel,
two with k=2, are known. Holding the 20 seconds fixed while varying
the breakpoint, averaging every permissible breakpoint and shuffling
the observed breakpoints within selected clusters are new diagnostics.
No selection based on the new outcomes.

## Fixed sample and scoring

Use the frozen tagprefix channel-specific 20 boundary offers ranked by
h_(k+2), without any reallocation. Keep channels separate. Compare
pairing ranks (1,2) with (b+1,b+2) at observed b=k, at b=2, and
averaged uniformly over b=2..11. Also report the mean excluding
each second's own k. No search for the best b. Exact means four
distinct uniquely nearest marks within 240 native samples with
opposite homogeneous Focal pairs in either order. Count every
unsupported proposal as a miss. Verify the stored boundary and
leading scores first on all 133 eligible seconds.

Decompose boundary shortlist hits minus leading shortlist hits as
the change in leading hits from replacing its shortlist by the
boundary shortlist, plus the paired change from b=2 to b=k on the
latter. Also show the expected hits on 20 uniform eligible seconds
for each fixed policy. Count paired wins, losses and ties, stratify
by k=2 versus k>2 and by cluster, and omit each cluster from the
fixed shortlist without refill.

## Conditional reference

Within each channel, independently permute observed k among selected
seconds in the same cluster. Hold the selected seconds and peak
ranks fixed. Compute the exact distribution of the number of hits
over all such assignments, counting repeated k with their original
multiplicities. Report the mean, upper-tail fraction including ties,
and how many seconds are in clusters with multiple k values. Repeat
within the k>2 subset alone. This is descriptive because h_(k+2)
already depends on k and the same records defined the hypothesis.
No independence, population significance or source inference.
