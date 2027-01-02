# Replace the enclosing ball by the actual pre-issue error box

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory mathematical refinement after a failed certificate.**
The [first uncertainty calculation](robust-plan.md) on the 183
screened windows gives 0.17755° to 0.18032° for its worst preferred
phase after both input costs. The spectral allowance used a ball of
radius e√160 around the pre-issue vector. This can spend too much
error on individual readings. I have derived the following sharper
allowance and suspect it may change the certificate. No new scores
with it have been computed.

Keep all 183 windows selected by the original spectral screen.
Do not select additional histories or change the fit, groups,
orientation model, alternative's cost, generator, threshold,
grid, rounding or comparison. Replace **only** the bound on
the planted coefficient displacement at each frequency j by
the maximum of ||M_j u||₂ over |u_i|≤0.095°. Prove the maximum
by sweeping the finite sign changes of M_jᵀv for a unit vector
v in the plane. Independently bound the same quantity above by
the largest e||M_jᵀv||₁ on 4096 uniform directions from zero
divided by cos(π/4096), plus 1e−8°. Use that conservative upper
value in the score and check the exact maximum lies between
the directional maximum minus 1e−8° and that upper value.

Report the resulting allowance range, fourth-group bound and
group omissions with the rule in the [original plan](plan.md).
Check direct pairs against sorted inputs. A lower endpoint
strictly above 0.19° certifies separation on those fixed histories
at the stated budgets. Otherwise leave it unresolved. The
coefficient cost can be sharp even if the resulting pair and group
bounds are conservative. Preserve the failed spectral calculation
and the original empirical rejection of field attribution.
