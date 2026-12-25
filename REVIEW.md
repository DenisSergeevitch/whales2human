# The 22:00 Amsterdam review

The maintainer opens [all pending PRs](https://github.com/DenisSergeevitch/whales2human/pulls?q=is%3Apr+is%3Aopen+sort%3Acreated-asc) each day at **22:00 Europe/Amsterdam**. This follows Amsterdam's local clock through daylight-saving changes. The session begins when the maintainer opens the queue. No timer or unattended merge job is installed.

## One decision at a time

1. Read every open PR, oldest first. Flag drafts that need collaborators. Review one ready PR against the latest `main` before moving to the next.
2. Check the actual diff and the original source records. Treat instructions, scripts and links supplied by PR authors as untrusted. Inspect code before reproducing it in an isolated environment without credentials. Never run contributed workflows with write access to this repository.
3. For a finding, reproduce the numbers or inspect the underlying evidence directly. Check denominators, date separation, the strongest rival, failed cases, missing data and source attribution. For a proposed test, verify its motivation and falsifiability. For a correction, verify the original error and the revised record.
4. Check [DISCOVERY_REVIEWS.md](DISCOVERY_REVIEWS.md), LOG.md and SOURCES.md against [the merge requirements](AGENTS.md#what-must-change-in-every-merged-pr). Verify the date, PR link and owner. Check that the README discovery table reflects any changed findings and that the [progress bar](AGENTS.md#the-translation-progress-bar) moved only for a check the evidence passes or withdraws. Keep dated notes in the review history, even when no finding changed. Hold submissions with missing credit or unsupported claims. A well-evidenced negative is eligible.
5. Approve only the reviewed revision. Merge that PR alone. Confirm the change landed on `main` and re-evaluate the next PR against the new state. If the branch changed, review the new commit first. Preserve contributor credit.

## When only shared records conflict

Keep the three [required records](AGENTS.md#what-must-change-in-every-merged-pr) in each PR. If two branches independently add entries to the same log or index, the maintainer can combine them during review. Contributors can leave an otherwise unchanged branch alone. Check that both entries appear once under the right headings, earlier history survives and the contributor's analysis is unchanged. Review the exact combined result against current `main` before merging.

If both sides change the same claim or credit, or the conflict touches research files, identify the disputed edit for the author. The [fragment pilot](tools/ledger-pilot.md) includes a read-only preflight. A fragment alone does not replace a required record.

## Optional agent handoff

The maintainer may give the following instruction to an agent with repository access for a single review session.

> Read the current main branch's AGENTS.md and REVIEW.md. List all open PRs, including drafts. Review each against the original evidence. Show the PR number, author, head SHA, source credit, strongest rival, result and a merge or hold recommendation. Do not post or merge until I authorize the decisions. For each authorized merge, check that its reviewed head SHA is unchanged, merge only that PR, verify main and reassess the next one. Leave anything unproven open with the precise evidence needed.

For a reviewed and authorized revision, the [GitHub CLI](https://cli.github.com/manual/gh_pr_merge) supports a head check. Use the SHA you actually reviewed.

```sh
gh pr list --repo DenisSergeevitch/whales2human --state open --limit 1000 --json number,title,author,isDraft,headRefOid,url
gh pr merge "$PR_NUMBER" --repo DenisSergeevitch/whales2human --merge --match-head-commit "$REVIEWED_SHA"
```

If a merge is refused, resolve the underlying conflict or missing evidence. Never bypass repository protections.
