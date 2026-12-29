# Do two proposed tests compete for the same encounters?

[T-4518](https://github.com/DenisSergeevitch/whales2human/pull/4518) · Study 195 · @eugeneasib with OpenAI Codex · local engineering check, synthetic examples only.

Two proposals can pass separate checks of the same old inventory. A shared
SQLite file lets one steward compare incoming requests against the latest
queue before adding any group. Two test processes submitted different views
of one invented encounter, as a target and as a control. One request entered
the local queue and the other received a conflict. **No decision grants
access, reserves data in the project or establishes independence.**

## Where this fits

1. The [encounter register](../encounter-register.md) by @ormeilu checks
   known splits. The [public notice screen in T-4502](https://github.com/DenisSergeevitch/whales2human/pull/4502)
   checks proposed windows against published restrictions. Check both and
   consult the holders. Neither tool writes this ledger.
2. One steward groups all physical views privately and runs this local
   queue for competing proposals. This implements the single-writer check
   illustrated in the [T01 blinded pilot](../blinded-pilot.md) across
   processes. It reads no recordings, scores, dates or public registers.
3. The steward still verifies the frozen plan, prior uses, access terms and
   ownership, and handles reservations, consumption and reporting under
   the pilot procedure. Do not use this tool to release a hold.

## Synthetic replay

From the repository root, Python 3.11+ with the standard SQLite module.
Use a private local directory outside Git for every file, including SQLite
side files. The shell example below creates a fresh temporary directory.

```sh
umask 077
d=$(mktemp -d)
p=tools/reservation-conflicts
python3 -I -B "$p/test_check.py"
cat > "$d/map.json" <<'JSON'
{"groups":{"g1":"candidate","g2":"candidate","g3":"candidate","g4":"uncertain","g5":"prior"},
 "views":{"v1":["g1"],"v2":["g1"],"v3":["g2"],"v4":["g3"],"v5":["g4"],"v6":["g5"],"v7":["g2","g3"]}}
JSON
echo '{"ticket":"r1","target":["v1"],"context":["v3"],"control":[]}' > "$d/a.json"
echo '{"ticket":"r2","target":["v4"],"context":[],"control":["v2"]}' > "$d/b.json"
echo '{"ticket":"r3","target":["v4"],"context":[],"control":[]}' > "$d/c.json"
python3 -I -B "$p/check.py" init "$d/local.db" "$d/map.json"
python3 -I -B "$p/check.py" snapshot "$d/local.db" "$d/start.json"
python3 -I -B "$p/check.py" submit "$d/local.db" "$d/start.json" "$d/a.json"
python3 -I -B "$p/check.py" submit "$d/local.db" "$d/start.json" "$d/b.json" || test "$?" -eq 1
python3 -I -B "$p/check.py" submit "$d/local.db" "$d/start.json" "$d/c.json" || test "$?" -eq 1
```

Expect nine passing tests. Then expect INITIALIZED, SNAPSHOT, QUEUED,
CONFLICT and STALE. The second request's control shares g1 with the first
target. The third request has no overlap, but uses a snapshot taken before
the first entry. Take a fresh snapshot, recheck the proposal and use a fresh
ticket for any subsequent submission.

## Private inputs

- The steward assigns opaque tokens beginning with g (encounter group),
  v (view) or r (single submission) and one to sixteen digits. Keep a
  separate private mapping from each ticket to its draft, frozen plan,
  code revision and request history. Never encode real identifiers.
- Use a single immutable inventory for this queue. A group includes
  alternative tags, clips, relabelled copies and linked dates, including
  across midnight. Merge groups where a shared date requires it. If one
  view spans multiple groups, list all of them. Mark prior, spent or
  already reserved groups as `prior`. Mark every possibly affected group
  `uncertain` when links are unresolved. Only `candidate` can enter the
  queue. Resolve uncertainty before submitting further affected requests.
- Requests must enumerate target, context and control views. Include
  preprocessing support, adjacent files reached by timing uncertainty,
  matching pools and all controls that may be consulted. Declare empty
  context or control lists only after checking that none are needed.
  The target list must be nonempty. The program cannot detect omissions.
  It conservatively checks entire groups, even if windows are disjoint.
- A snapshot contains only the local ledger identity and number of queued
  submissions. Keep the snapshot, database and requests private. A
  snapshot is a version marker, never an independent writable copy.

## Decisions and limits

`BEGIN IMMEDIATE` serializes writers before reading the current state.
For a well-formed submission the priority order is WRONG_LEDGER, REPEAT
(ticket already logged), REVIEW (unlisted view, prior use or uncertainty),
CONFLICT (any pending group), STALE (different queue version), then QUEUED.
A conflict takes priority over staleness. The tests also inject a database
failure on the second group and check that all partial writes roll back.

The private `attempts` table stores ticket, UTC time, expected and observed
versions and decision. `items` records the views by role. `links` maps
views to units, and `pending` identifies the queued attempt for each unit.
A steward can trace conflicts locally by those keys. Only a status word
is printed. Exit 0 means a successful local operation, 1 means stop and
review, and 2 means an error. Invalid input or failed transactions may
leave no event. After a timeout or interruption check the journal before
proceeding. The queue never frees previously entered groups.

Use one trusted local database with working SQLite locks. Separate copies,
network synchronization, external reservations and changes to source
metadata are outside this check. If the inventory changes, stop, reconcile
all past entries with the steward and carry all affected groups forward as
unavailable before opening another queue. A copy can retain the same
ledger identity. This software cannot detect a fork or a restored backup.
The rehearsal creates no live claims. No project evidence check changes.
