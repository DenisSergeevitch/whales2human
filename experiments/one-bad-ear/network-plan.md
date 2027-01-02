# Can sparse distant receivers also contradict a single fault?

27 December 2026 · T-3788 · Performed by: @weals-theater with OpenAI Codex

Exploratory follow-up **after** the [three-channel score](result.txt),
before computing any network scores. Of the 29 flagged separated
pairs only 10 fail the planned local rule, versus 1/23 similar pairs.
Nine of the ten are early B. We inspected summary delays in
`delays.csv.gz` for lines 9430/9432, 13206/13208, 6895/6896,
11536/11537, 11612/11613/11614, 198/201. In particular 13206/13208
have some remote delay differences close to 40 ms despite a local
contradiction. Timing at the other site could constrain which
receiver was unreliable. Incomplete lists could instead leave too
few common arrivals to reject anything further.

Use only the same 52 resolved flags from the [first plan](plan.md),
same inputs, units, clique labels (+ or −) and nights, and the
same score parameters 10 m/s with ±1 ms, stressed at 20 m/s with
±3 ms. No cutting timestamps to a window. Use all seven hydrophones
A1, A2, A3, C, B1, B2, B3 in the decisive file for **the local
site**. Merge and deduplicate on each sensor, counting an absent
train/sensor row as an empty list. Require each key/receiver to be
unique. N is the number of distinct marks on the local anchor (A1
or B1). Even if the anchor itself is the discarded sensor, keep N
as the scale of a hypothetical upper bound on contributing emissions.

For any retained sensors i,j with n_i and n_j listed arrivals, let
M_ij be the maximum match count in the first plan, zero for an empty
list. Suppose each retained mark is direct, corresponds to a distinct
emission on that sensor, and collectively they cover at most
N + floor(N/10) emissions. Then n_i + n_j − M_ij cannot exceed this
number. Unrepresented emissions do not count. This is a scenario
budget, **not** a coverage estimate. Allow arbitrary missing receivers
on any emission and arbitrary order-preserving rematching for each
pair of lists independently. Also report the exact extra budget
needed for these pairwise inequalities, with and without a faulty
sensor. Equal rates and unconstrained fixed geometry as before.

Draw a conflict edge at each violation. Find the smallest number
of sensors whose deletion removes all edges by checking every
subset, including choices of any one sensor. This is only a lower
bound on how many are unreliable under the scenario. Passing need
not imply any common alignment, shared emission clock or source.
Check the same calculation first restricted to the three local
channels. Replacing the smaller-list fraction by an anchor budget
can change a result even before any remote measurement enters.

Expect distant lists to add at least one one-fault rejection in
the flagged separated group surviving the three-local budget.
If none, record a failed extension. Tabulate classes, extra
rejections versus the same local budget, their nights and locators,
omitting early site B as in the plan, and leaving out each night.
Distinguish each setting from the primary result. Verify the
network-bound rejections by independently checking all edges needed
for the bound and the minimum cover. No frequency, caller identity,
silence or replication inference.
