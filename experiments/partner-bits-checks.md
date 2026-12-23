# Additional checks after scoring

On 364 S01 turns the earlier opening lost 0.120433 bits per turn
under equal-date weights. The 15-turn sw103a check was positive.
The worst miss at source rows 1685/1686 cost 57.44 bits in a single
turn. An initial A gap of 4 microseconds was noted. Removing that turn
from fixed predictions and omitting its whole date were already known
to preserve the negative direction. Primary rules and results stand.

1. Check the original row's units, count, sum and presence in the
   corresponding S19A reannotation of this same day. This is a separate
   provenance check. Only sw103a remains eligible as the transfer set.
   Do not assume a transcription error or a biological interpretation.
2. Remove A 1685 and B 1686 as one scored pair from training and scoring,
   preserving the rest of the original turns and histories. Refit all folds.
   Refit after removing the full date and after separately omitting
   each of the other dates. Keep the pre-specified held-out-day scheme.
3. Without removing any marks, limit each test feature to the training
   range in its own fold and k, for both H and F. Leave training untouched.
   Separately mix each fitted stop probability with the fair coin
   (0.99 times the fitted probability plus 0.005). These are diagnostic
   models chosen after seeing the scores, never alternative primary tests.
4. Quantify the concentration of the extra day's gain and the effect
   of deleting its largest positive turn from fixed predictions.
   The original model and its transfer result cannot be replaced.
