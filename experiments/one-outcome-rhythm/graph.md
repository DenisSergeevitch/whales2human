# Why earlier form can predict a dive with no response

Two rival causal graphs for the passive part of the simulator share arrows from the latent state H to the source sign F and to prior movement X. Both X and the observed environment E influence the next action Y. The received sign R copies F in the absence of an intervention.

* World 2 adds an arrow from R to Y. There is no additional direct influence from H.
* World 4 adds an arrow from H to Y. There is no effect from R.

Because F = H and R = F under passive recording, the two expressions for the action probability agree for every possible input. The graphs still disagree if only the sign reaching the receiver changes. Conditioning on X and E leaves the path F ← H → Y open in world 4. Even an exact measure of H would lack passive variation in F at fixed H here. A directional prediction, a high conditional information score and a matched risk difference can therefore agree in both worlds. Earlier actions and environment do not exhaust the possible common causes in worlds 5–8 and 10 either.

In the artificial randomized part the original or inverted arm is assigned independently of the latent state. The signed difference between arms within the sent sign supplies variation in R. Replacing the sent sign by its measured proxy and disturbing outcome timing weakens this contrast. A physical occlusion, for example, could also affect movement directly or change the reliability of the tag. Such a process would require a separate causal graph and justification of both independence and exclusion.

## Interpretation of the seven approaches

1. Linear one-step prediction uses the prior state and environment with or without the earlier sender form. It is the one-lag reduction in mean squared prediction error, not a time series significance test.
2. Conditional information in bits is the one-step transfer entropy with this history. A plug-in estimate may be positive even for independence.
3. The graph comparison above specifies the missing causal assumptions.
4. The Wald ratio uses the measured sign times randomized arm in the original and inverted subset. A unit slope corresponds to one unit on the −1 to +1 scale. Double the slope to span both signs. The ratio is diagnostic, with the received sign stipulated to be available for that calculation only.
5. Exact matching on X and E standardizes differences between sent signs to the four observed cell frequencies. No unmeasured confounding is removed by design.
6. The block comparisons evaluate assignment effects without using compliance or the latent state as a selection criterion.
7. For additive bias bounded by b the smallest compatible absolute contrast is max(0, |estimate| − b) before accounting for sampling uncertainty. Values of b are assumed for sensitivity, never identified from these rows.
