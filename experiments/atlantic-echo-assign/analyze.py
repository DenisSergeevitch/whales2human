#!/usr/bin/env python3
"""Exploratory audit of Atlantic echo-finder geometry (#5447), within-window 1-to-1
maximum bipartite matching, overlapping 30 s windows, and clustered uncertainty on #5251 cutoffs.

Standard library only (Python 3.11+). Reads pinned Git blobs (or optional files under
--data-dir / $WHALES_DATA_DIR), verifies all 13 input SHA-256 digests and frozen plan.md
SHA-256, runs built-in synthetic tests, reproduces #5251 as a hard gate, and writes
experiments/atlantic-echo-assign/summary.txt (or checks it with --no-write).

Algorithms in analyze.py:
- Out-of-fold cutoffs: descending score sweep with exact integer cross-products.
- Maximum bipartite matching: Hopcroft-Karp (layered BFS + multi-path DFS).
- Uniqueness / ambiguity: direct edge-deletion (G \\ {e}) and vertex-deletion (G - u)
  re-matching checks.
- Secondary min-residual tie-breaker: Bellman-Ford (SPFA) successive shortest augmenting
  path min-cost max-flow with exact residual-tie audit and lexicographic refinement.

Usage:
    python3 -I -B experiments/atlantic-echo-assign/analyze.py --self-test
    python3 -I -B experiments/atlantic-echo-assign/analyze.py
    python3 -I -B experiments/atlantic-echo-assign/analyze.py --no-write
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import math
import os
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict, deque
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAN_PATH = HERE / "plan.md"
SUMMARY_PATH = HERE / "summary.txt"

PLAN_SHA256 = "e8fe8491c4d34bbae4fcc860974b8ce08a5840ea4d56da846528fc802560417a"

REV_BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
REV_BEAT = "dfb6265327f568eb399cbf8bfa17026538b8e67e"
REV_FOUND = "feb91e420427298c3be07da54c60c8229f620afa"

VOTE_DEPLOYMENTS = (
    "BLE2018-384",
    "BLE2019-705",
    "SAV2018-509",
    "WIL2018-504",
    "HAT2018-501",
    "HAT2019-378",
    "VAC2018-510",
    "VAC2019-510",
)

KNOWN_MISSED_PROPELLERS = (
    "VAC2019-510_20200308T180101Z",
    "VAC2019-510_20200308T182101Z",
)

PINNED_INPUTS = (
    (REV_BASE, "experiments/echo-version-4/new/atlantic-recordings.csv.gz",
     "87e3da75d98a6120822bfc7261c9c2a835ed2cfae36d30e6de1efd90286d59c7"),
    (REV_BASE, "experiments/echo-version-4/new/atlantic-lines.csv.gz",
     "aa39845b2d9bb64c69499dbe6371f8cc0390a332ff7be3811f33c1dab6e0946e"),
    (REV_BASE, "experiments/echo-version-4/new/atlantic-minutes.csv.gz",
     "a8be314235e68e11cd5f34cf0e61b6a01df3ae06868d4f4d7ed9f37ee0315677"),
    (REV_BEAT, "experiments/whale-minutes/beats.csv.gz",
     "8a762ec685005ed0146476366aed58b6a46c82ca8ecd444de815834919d24421"),
    (REV_BEAT, "experiments/whale-minutes/whales/BLE2018-384.csv.gz",
     "f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4"),
    (REV_BEAT, "experiments/whale-minutes/whales/BLE2019-705.csv.gz",
     "db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e"),
    (REV_BEAT, "experiments/whale-minutes/whales/SAV2018-509.csv.gz",
     "b6d4bee424e63963bf634969441f0b8d214932bab09ec1f2b853aa3cb6149144"),
    (REV_BEAT, "experiments/whale-minutes/whales/WIL2018-504.csv.gz",
     "2fd3e6686ee714caf626612f03eb74e6cd36145f9bf3ba56c386a9d6fd89e08e"),
    (REV_BEAT, "experiments/whale-minutes/whales/HAT2018-501.csv.gz",
     "aede0fa88516a820216e7320afe9b4da544963369005088c8a5f470f5e501df2"),
    (REV_BEAT, "experiments/whale-minutes/whales/HAT2019-378.csv.gz",
     "34d1083141bbbffe3aaec9f6c2d71eaf6b3d31c0831727046dc20b77c20ca26e"),
    (REV_BEAT, "experiments/whale-minutes/whales/VAC2018-510.csv.gz",
     "ac5cba2e7f6eb325f0e575dac3292d7610b33b7f6fa24ccbc338931c74e87265"),
    (REV_BEAT, "experiments/whale-minutes/whales/VAC2019-510.csv.gz",
     "cd95f24a0752de8038da8c0f8510142795dbfb87f378fc33aa6e4365a87ab0b0"),
    (REV_FOUND, "experiments/found-again/version4.csv.gz",
     "34b518d331c0ade3dbd758f18ce9f0645bdc48043bb11d1172af3ba2fa270fd0"),
)

SEED = 4607
DRAWS = 10000
CELLS = ("old_many", "old_1to1", "right_many", "right_1to1")
RESIDUAL_TOL = 1e-9
SCORE_TOL = 1e-9


def load_bytes(rev: str, rel_path: str, expected_sha256: str, data_dir: Path | None) -> bytes:
    """Load pinned compressed CSV bytes from optional data_dir override or Git blob."""
    raw: bytes | None = None
    source_desc = f"git:{rev}:{rel_path}"
    if data_dir is not None:
        candidate = data_dir / rel_path
        if candidate.is_file():
            raw = candidate.read_bytes()
            source_desc = str(candidate)
    if raw is None:
        raw = subprocess.check_output(["git", "show", f"{rev}:{rel_path}"], cwd=ROOT)
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected_sha256:
        raise ValueError(f"SHA-256 mismatch for {source_desc}: expected {expected_sha256}, got {actual}")
    return raw


def parse_gz_csv_bytes(blob: bytes) -> list[dict[str, str]]:
    with io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(blob)), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def finite_float(value: str) -> float:
    x = float(value)
    if not math.isfinite(x):
        raise ValueError(f"Non-finite numeric value: {value!r}")
    return x


def exact_median(values: list[float]) -> float:
    ordered = sorted(values)
    n = len(ordered)
    if n == 0:
        raise ValueError("Empty list for median")
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return 0.5 * (ordered[mid - 1] + ordered[mid])


def parse_recording_key(key: str) -> tuple[str, datetime]:
    recorder, stamp = key.rsplit("_", 1)
    if not re.fullmatch(r"\d{8}T\d{6}Z", stamp):
        raise ValueError(f"Invalid UTC recording timestamp: {key!r}")
    return recorder, datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")


def unique_index(rows: list[dict[str, str]], key_fn) -> dict:
    out = {}
    for row in rows:
        k = key_fn(row)
        if k in out:
            raise ValueError(f"Duplicate key: {k!r}")
        out[k] = row
    return out


def line_backed_label(row: dict[str, str]) -> int:
    ans = int(row["answer"])
    side = int(row["side"])
    if ans not in (-1, 0, 1) or side not in (-1, 0, 1):
        raise ValueError(f"Invalid judge flags: answer={ans}, side={side}")
    return max(ans, side)


def select_cutoff(old_labels: list[int], new_pairs: list[tuple[float, int]]) -> float | None:
    """Exact #5251 descending score sweep with integer cross-product noninferiority."""
    n_old = len(old_labels)
    if n_old < 20:
        return None
    good_old = sum(old_labels)
    by_score: dict[float, list[int]] = defaultdict(lambda: [0, 0])
    for score, lbl in new_pairs:
        by_score[score][0] += 1
        if lbl == 1:
            by_score[score][1] += 1
    chosen = None
    total_new = 0
    good_new = 0
    for score in sorted(by_score, reverse=True):
        cnt, gd = by_score[score]
        total_new += cnt
        good_new += gd
        if total_new >= 20 and good_new * n_old >= good_old * total_new:
            chosen = score
    return chosen


# ---------------------------------------------------------------------------
# Bipartite Matching (Hopcroft-Karp), Direct Deletion Ambiguity, and
# Bellman-Ford Min-Cost Max-Flow Secondary Tie-Breaking
# ---------------------------------------------------------------------------

def hopcroft_karp(
    n_left: int,
    n_right: int,
    adj: list[list[int]],
    forbid_edge: tuple[int, int] | None = None,
    forbid_left: int = -1,
    forbid_right: int = -1,
) -> tuple[int, list[int], list[int]]:
    """Hopcroft-Karp maximum bipartite matching with optional vertex/edge exclusions."""
    pair_u = [-1] * n_left
    pair_v = [-1] * n_right
    dist = [0] * n_left
    inf = 10**9

    def bfs() -> bool:
        q: deque[int] = deque()
        found = False
        for u in range(n_left):
            if u == forbid_left:
                dist[u] = inf
            elif pair_u[u] == -1:
                dist[u] = 0
                q.append(u)
            else:
                dist[u] = inf
        while q:
            u = q.popleft()
            du = dist[u]
            for v in adj[u]:
                if v == forbid_right:
                    continue
                if forbid_edge is not None and u == forbid_edge[0] and v == forbid_edge[1]:
                    continue
                pu = pair_v[v]
                if pu == -1:
                    found = True
                elif dist[pu] == inf:
                    dist[pu] = du + 1
                    q.append(pu)
        return found

    def dfs(u: int) -> bool:
        du = dist[u]
        for v in adj[u]:
            if v == forbid_right:
                continue
            if forbid_edge is not None and u == forbid_edge[0] and v == forbid_edge[1]:
                continue
            pu = pair_v[v]
            if pu == -1 or (dist[pu] == du + 1 and dfs(pu)):
                pair_u[u] = v
                pair_v[v] = u
                return True
        dist[u] = inf
        return False

    matching = 0
    while bfs():
        for u in range(n_left):
            if u != forbid_left and pair_u[u] == -1 and dfs(u):
                matching += 1
    return matching, pair_u, pair_v


def spfa_min_cost_max_flow(
    n_left: int,
    n_right: int,
    edges: list[tuple[int, int, float]],
    forbid_edge: tuple[int, int] | None = None,
    forbid_left: set[int] | None = None,
    forbid_right: set[int] | None = None,
) -> tuple[int, float, list[tuple[int, int]]]:
    """Successive shortest augmenting path (Bellman-Ford / SPFA) for min-cost max-cardinality matching."""
    src = 0
    snk = n_left + n_right + 1
    n_nodes = snk + 1
    graph: list[list[list]] = [[] for _ in range(n_nodes)]

    def add_arc(u: int, v: int, cap: int, cost: float) -> None:
        graph[u].append([v, cap, cost, len(graph[v])])
        graph[v].append([u, 0, -cost, len(graph[u]) - 1])

    for i in range(n_left):
        if forbid_left and i in forbid_left:
            continue
        add_arc(src, 1 + i, 1, 0.0)
    for j in range(n_right):
        if forbid_right and j in forbid_right:
            continue
        add_arc(1 + n_left + j, snk, 1, 0.0)
    edge_records: list[tuple[int, int, int]] = []
    for i, j, cost in edges:
        if forbid_left and i in forbid_left:
            continue
        if forbid_right and j in forbid_right:
            continue
        if forbid_edge is not None and i == forbid_edge[0] and j == forbid_edge[1]:
            continue
        u = 1 + i
        v = 1 + n_left + j
        idx = len(graph[u])
        add_arc(u, v, 1, cost)
        edge_records.append((i, j, idx))

    flow = 0
    total_cost = 0.0
    eps = 1e-13
    while True:
        dist = [math.inf] * n_nodes
        parent_v = [-1] * n_nodes
        parent_e = [-1] * n_nodes
        in_q = [False] * n_nodes
        dist[src] = 0.0
        q: deque[int] = deque([src])
        in_q[src] = True
        while q:
            u = q.popleft()
            in_q[u] = False
            du = dist[u]
            for ei, arc in enumerate(graph[u]):
                v, cap, cost, _ = arc
                if cap > 0 and du + cost < dist[v] - eps:
                    dist[v] = du + cost
                    parent_v[v] = u
                    parent_e[v] = ei
                    if not in_q[v]:
                        q.append(v)
                        in_q[v] = True
        if not math.isfinite(dist[snk]):
            break
        flow += 1
        total_cost += dist[snk]
        v = snk
        while v != src:
            u = parent_v[v]
            ei = parent_e[v]
            rev = graph[u][ei][3]
            graph[u][ei][1] -= 1
            graph[v][rev][1] += 1
            v = u

    matched: list[tuple[int, int]] = []
    for i, j, idx in edge_records:
        if graph[1 + i][idx][1] == 0:
            matched.append((i, j))
    matched_set = set(matched)
    exact_cost = math.fsum(cost for i, j, cost in edges if (i, j) in matched_set)
    return flow, exact_cost, matched


def canonical_min_residual_matching(
    n_left: int,
    n_right: int,
    edges: list[tuple[int, int, float]],
    left_meta: list[tuple[int, float]],
    right_meta: list[int],
    expected_card: int,
) -> tuple[bool, list[tuple[int, int]]]:
    """Compute min-residual max-cardinality matching, test residual uniqueness within 1e-9 ms,
    and apply exact secondary tie-breaking (max score sum, then lexicographic (minute_id, line_id)).
    """
    if expected_card == 0:
        return False, []
    flow, best_res, matched = spfa_min_cost_max_flow(n_left, n_right, edges)
    if flow != expected_card:
        raise RuntimeError(f"MCMF cardinality mismatch: {flow} != {expected_card}")

    tied = False
    for e in matched:
        alt_flow, alt_res, _ = spfa_min_cost_max_flow(n_left, n_right, edges, forbid_edge=e)
        if alt_flow == expected_card and (alt_res - best_res) <= RESIDUAL_TOL:
            tied = True
            break
    if not tied:
        return False, sorted(matched, key=lambda pair: (right_meta[pair[1]], left_meta[pair[0]][0]))

    # Residual tie exists: exact 2-pass SPFA-bounded Branch-and-Bound over all full
    # maximum-cardinality matchings strictly satisfying sum_residual <= best_res + 1e-9.
    res_map = {(i, j): r for i, j, r in edges}
    budget = best_res + RESIDUAL_TOL
    right_order = sorted(range(n_right), key=lambda j: right_meta[j])
    adj_r: dict[int, list[int]] = {j: [] for j in range(n_right)}
    for i, j, _ in edges:
        adj_r[j].append(i)
    for j in adj_r:
        adj_r[j].sort(key=lambda i: left_meta[i][0])
    scores = [left_meta[i][1] for i in range(n_left)]
    left_by_score_desc = sorted(range(n_left), key=lambda i: scores[i], reverse=True)

    def score_upper_bound(used_l: set[int], rem_need: int) -> float:
        if rem_need == 0:
            return 0.0
        total = 0.0
        taken = 0
        for i in left_by_score_desc:
            if i not in used_l:
                total += scores[i]
                taken += 1
                if taken == rem_need:
                    break
        return total if taken == rem_need else -math.inf

    def min_rem_residual(pos: int, used_l: set[int], rem_need: int) -> float | None:
        if rem_need == 0:
            return 0.0
        forbid_r = set(right_order[:pos])
        fl, min_r, _ = spfa_min_cost_max_flow(
            n_left, n_right, edges, forbid_left=used_l, forbid_right=forbid_r
        )
        if fl != rem_need:
            return None
        return min_r

    # Pass 1: exact maximum total score over all full matchings strictly satisfying
    # (math.fsum(residuals) - best_res) <= RESIDUAL_TOL (conservative +1e-12 only for branch pruning).
    best_score = -math.inf

    def dfs_max_score(
        pos: int,
        used_l: set[int],
        chosen: list[tuple[int, int]],
        rem_need: int,
        acc_res: float,
        acc_score: float,
    ) -> None:
        nonlocal best_score
        if rem_need == 0:
            full_res = math.fsum(res_map[e] for e in chosen)
            full_sc = math.fsum(scores[i] for i, _ in chosen)
            if (full_res - best_res) <= RESIDUAL_TOL and full_sc > best_score:
                best_score = full_sc
            return
        if n_right - pos < rem_need:
            return
        if acc_score + score_upper_bound(used_l, rem_need) <= best_score - 1e-12:
            return
        rem_min = min_rem_residual(pos, used_l, rem_need)
        if rem_min is None or acc_res + rem_min > budget + 1e-12:
            return
        j = right_order[pos]
        for i in adj_r[j]:
            if i in used_l:
                continue
            r_ij = res_map[(i, j)]
            if acc_res + r_ij <= budget + 1e-12:
                used_l.add(i)
                chosen.append((i, j))
                dfs_max_score(pos + 1, used_l, chosen, rem_need - 1, acc_res + r_ij, acc_score + scores[i])
                chosen.pop()
                used_l.remove(i)
        if n_right - (pos + 1) >= rem_need:
            dfs_max_score(pos + 1, used_l, chosen, rem_need, acc_res, acc_score)

    dfs_max_score(0, set(), [], expected_card, 0.0, 0.0)
    if not math.isfinite(best_score):
        raise RuntimeError("Failed to determine exact max score on residual-tied window")

    # Pass 2: exact lexicographically smallest sorted ((minute_id, line_id), ...) among all
    # full matchings strictly satisfying (full_res - best_res) <= 1e-9 and (best_score - full_sc) <= 1e-9.
    def dfs_lex_first(
        pos: int,
        used_l: set[int],
        chosen: list[tuple[int, int]],
        rem_need: int,
        acc_res: float,
        acc_score: float,
    ) -> list[tuple[int, int]] | None:
        if rem_need == 0:
            full_res = math.fsum(res_map[e] for e in chosen)
            full_sc = math.fsum(scores[i] for i, _ in chosen)
            if (full_res - best_res) <= RESIDUAL_TOL and (best_score - full_sc) <= SCORE_TOL:
                return list(chosen)
            return None
        if n_right - pos < rem_need:
            return None
        if acc_score + score_upper_bound(used_l, rem_need) < best_score - SCORE_TOL - 1e-12:
            return None
        rem_min = min_rem_residual(pos, used_l, rem_need)
        if rem_min is None or acc_res + rem_min > budget + 1e-12:
            return None
        j = right_order[pos]
        for i in adj_r[j]:
            if i in used_l:
                continue
            r_ij = res_map[(i, j)]
            if acc_res + r_ij <= budget + 1e-12:
                used_l.add(i)
                chosen.append((i, j))
                found = dfs_lex_first(
                    pos + 1, used_l, chosen, rem_need - 1, acc_res + r_ij, acc_score + scores[i]
                )
                chosen.pop()
                used_l.remove(i)
                if found is not None:
                    return found
        if n_right - (pos + 1) >= rem_need:
            return dfs_lex_first(pos + 1, used_l, chosen, rem_need, acc_res, acc_score)
        return None

    chosen = dfs_lex_first(0, set(), [], expected_card, 0.0, 0.0)
    if chosen is None or len(chosen) != expected_card:
        raise RuntimeError("Canonical tie-breaker failed to find exact optimal matching")
    if (math.fsum(res_map[e] for e in chosen) - best_res) > RESIDUAL_TOL:
        raise RuntimeError("Canonical tie-breaker violated full-matching residual budget")
    if (best_score - math.fsum(scores[i] for i, _ in chosen)) > SCORE_TOL:
        raise RuntimeError("Canonical tie-breaker violated full-matching score tolerance")
    return True, sorted(chosen, key=lambda pair: (right_meta[pair[1]], left_meta[pair[0]][0]))


def solve_window(
    left_lines: list[tuple[int, float, float, float, float]],
    right_targets: list[tuple[int, str, float, float, list[tuple[float, float]]]],
    geometry: str,
    delta_ms: float,
    need_canonical: bool = True,
) -> dict:
    """Evaluate one window W = (recording, mid_W) for one finder, geometry, and delay shift."""
    n_left = len(left_lines)
    n_right = len(right_targets)
    adj: list[list[int]] = [[] for _ in range(n_left)]
    edges: list[tuple[int, int, float]] = []
    target_deg = [0] * n_right
    line_deg = [0] * n_left

    for i, (line_id, mid_l, ms_l, way_l, score_l) in enumerate(left_lines):
        for j, (minute_id, whale, mid_t, ms_t, echoes_t) in enumerate(right_targets):
            if abs(mid_t - mid_l) > 20.0:
                continue
            if geometry == "old":
                offset = mid_t - mid_l
                res = abs(ms_l + way_l * offset - 1.0 - (ms_t + delta_ms))
            elif geometry == "right":
                res = exact_median(
                    [abs((ms_l + way_l * (t_i - mid_l)) - 1.0 - (g_i + delta_ms)) for t_i, g_i in echoes_t]
                )
            else:
                raise ValueError(f"Unknown geometry: {geometry}")
            if res < 4.0:
                adj[i].append(j)
                edges.append((i, j, res))
                target_deg[j] += 1
                line_deg[i] += 1

    many_hits = sum(1 for d in target_deg if d >= 1)
    many_hit_targets = [right_targets[j][0] for j in range(n_right) if target_deg[j] >= 1]
    many_used_lines = [left_lines[i][0] for i in range(n_left) if line_deg[i] >= 1]
    shared_line = n_right >= 2 and any(d >= 2 for d in line_deg)

    card, pair_u, pair_v = hopcroft_karp(n_left, n_right, adj)

    # Unweighted ambiguity checks (only meaningful when card >= 1)
    ambiguous_matching = False
    ambiguous_target_set = False
    forced_hit = 0
    ambiguous_target = 0
    forced_miss = 0

    if card == 0:
        forced_miss = n_right
    else:
        for i in range(n_left):
            j = pair_u[i]
            if j != -1:
                alt_card, _, _ = hopcroft_karp(n_left, n_right, adj, forbid_edge=(i, j))
                if alt_card == card:
                    ambiguous_matching = True
                    break

        for j in range(n_right):
            if pair_v[j] != -1:
                alt_card, _, _ = hopcroft_karp(n_left, n_right, adj, forbid_right=j)
                if alt_card < card:
                    forced_hit += 1
                else:
                    ambiguous_target += 1
                    ambiguous_target_set = True
            else:
                possible = False
                for i in range(n_left):
                    if j in adj[i]:
                        alt_card, _, _ = hopcroft_karp(
                            n_left, n_right, adj, forbid_left=i, forbid_right=j
                        )
                        if 1 + alt_card == card:
                            possible = True
                            break
                if possible:
                    ambiguous_target += 1
                    ambiguous_target_set = True
                else:
                    forced_miss += 1

    if forced_hit + ambiguous_target + forced_miss != n_right:
        raise RuntimeError("Target ambiguity partition mismatch")
    if ambiguous_target_set and not ambiguous_matching:
        raise RuntimeError("Logical impossibility: target_set ambiguous without matching ambiguity")
    if not ambiguous_target_set and forced_hit != card:
        raise RuntimeError("Logical impossibility: unambiguous target set with forced_hit != card")

    min_res_tied = False
    canon_hit_targets: list[int] = []
    canon_used_lines: list[int] = []
    canon_pairs_out: tuple[tuple[int, int], ...] = ()
    if need_canonical and card > 0:
        left_meta = [(row[0], row[4]) for row in left_lines]
        right_meta = [row[0] for row in right_targets]
        min_res_tied, canon_pairs = canonical_min_residual_matching(
            n_left, n_right, edges, left_meta, right_meta, card
        )
        canon_hit_targets = [right_targets[j][0] for _, j in canon_pairs]
        canon_used_lines = [left_lines[i][0] for i, _ in canon_pairs]
        canon_pairs_out = tuple((right_targets[j][0], left_lines[i][0]) for i, j in canon_pairs)

    return {
        "n_targets": n_right,
        "many_hits": many_hits,
        "one_to_one_hits": card,
        "loss": many_hits - card,
        "shared_line": shared_line,
        "ambiguous_matching": ambiguous_matching,
        "ambiguous_target_set": ambiguous_target_set,
        "min_res_tied": min_res_tied,
        "forced_hit": forced_hit,
        "ambiguous_target": ambiguous_target,
        "forced_miss": forced_miss,
        "many_hit_targets": set(many_hit_targets),
        "canon_hit_targets": set(canon_hit_targets),
        "many_used_lines": set(many_used_lines),
        "canon_used_lines": set(canon_used_lines),
        "canon_pairs": canon_pairs_out,
    }


# ---------------------------------------------------------------------------
# Data preparation, Strict Pre-Scoring #5251 Gate, and Cohort Evaluation
# ---------------------------------------------------------------------------

def load_all_inputs(data_dir: Path | None) -> dict:
    # Step 1: Verify frozen plan.md SHA-256 and ALL 13 input SHA-256 digests BEFORE parsing any row.
    plan_bytes = PLAN_PATH.read_bytes()
    plan_sha = hashlib.sha256(plan_bytes).hexdigest()
    if plan_sha != PLAN_SHA256:
        raise ValueError(f"plan.md SHA-256 mismatch: expected {PLAN_SHA256}, got {plan_sha}")

    raw_blobs = {}
    for rev, rel, sha in PINNED_INPUTS:
        raw_blobs[rel] = load_bytes(rev, rel, sha, data_dir)

    # Step 2: Only after all 14 SHA-256 digests pass, decompress and parse CSV tables.
    by_path = {rel: parse_gz_csv_bytes(blob) for rel, blob in raw_blobs.items()}

    recordings = by_path["experiments/echo-version-4/new/atlantic-recordings.csv.gz"]
    lines_raw = by_path["experiments/echo-version-4/new/atlantic-lines.csv.gz"]
    minutes_raw = by_path["experiments/echo-version-4/new/atlantic-minutes.csv.gz"]
    beats_raw = by_path["experiments/whale-minutes/beats.csv.gz"]
    echoes_raw = by_path["experiments/found-again/version4.csv.gz"]
    whales_by_rec = {
        dep: by_path[f"experiments/whale-minutes/whales/{dep}.csv.gz"]
        for dep in VOTE_DEPLOYMENTS
    }

    # Propeller screen (#5228)
    propeller_keys: set[str] = set()
    for dep in VOTE_DEPLOYMENTS:
        beat_lookup = unique_index(
            [r for r in beats_raw if r["recorder"] == dep],
            lambda r: (r["recording"], r["whale"]),
        )
        whale_lookup = unique_index(
            whales_by_rec[dep],
            lambda r: (r["recording"], r["whale"]),
        )
        if whale_lookup.keys() != beat_lookup.keys():
            raise ValueError(f"Incomplete propeller join for {dep}")
        for k, wrow in whale_lookup.items():
            if finite_float(wrow["uneven"]) >= 8.0 and finite_float(beat_lookup[k]["power"]) >= 6.0:
                propeller_keys.add(f"{dep}_{k[0]}")

    # Manifest validation & transitive UTC midnight date grouping
    manifest = unique_index(recordings, lambda r: r["recording"])
    recording_starts: dict[str, datetime] = {}
    adjacent_dates: dict[datetime, datetime] = {}
    manifest_errors: set[str] = set()
    vote_set = set(VOTE_DEPLOYMENTS)

    for key, row in manifest.items():
        recorder, stamp = parse_recording_key(key)
        if recorder not in vote_set:
            continue
        if row["error"]:
            manifest_errors.add(key)
            continue
        dur = finite_float(row["seconds"])
        if dur <= 0.0:
            raise ValueError(f"Non-positive duration for {key}: {dur}")
        start_day = stamp.replace(hour=0, minute=0, second=0)
        recording_starts[key] = start_day
        end_dt = stamp + timedelta(seconds=dur)
        cur = start_day
        nxt = cur + timedelta(days=1)
        while nxt < end_dt:
            adjacent_dates[nxt] = cur
            cur = nxt
            nxt += timedelta(days=1)

    recording_dates: dict[str, str] = {}
    for key, d in recording_starts.items():
        cur = d
        while cur in adjacent_dates:
            cur = adjacent_dates[cur]
        recording_dates[key] = cur.strftime("%Y%m%d")

    midnight_links = [f"{a:%Y%m%d}/{b:%Y%m%d}" for b, a in sorted(adjacent_dates.items())]

    # Index per-echo rows from version4.csv.gz
    echo_book: dict[tuple[str, str], list[tuple[float, float]]] = defaultdict(list)
    for erow in echoes_raw:
        echo_book[(erow["recording"], erow["whale"])].append(
            (finite_float(erow["t"]), finite_float(erow["ms"]))
        )

    # Parse lines and minutes
    lines_by_rec: dict[str, list[tuple[int, str, float, float, float, float, int]]] = defaultdict(list)
    minutes_by_rec: dict[str, list[tuple[int, str, float, float, list[tuple[float, float]]]]] = defaultdict(list)
    error_lines = 0
    error_minutes = 0
    early_minutes = 0
    seen_min_keys: set[tuple[str, str, float]] = set()
    echo_missing = 0
    echo_pair_mismatch = 0
    echo_median_mismatch = 0

    for line_id, row in enumerate(lines_raw, 2):
        key = row["recording"]
        if key not in manifest:
            raise ValueError(f"Line recording missing from manifest: {key}")
        if row["finder"] not in ("old", "new"):
            continue
        if key in manifest_errors:
            error_lines += 1
        if key in recording_dates:
            lines_by_rec[key].append((
                line_id,
                row["finder"],
                finite_float(row["mid"]),
                finite_float(row["ms"]),
                finite_float(row["way"]),
                finite_float(row["score"]),
                line_backed_label(row),
            ))

    for minute_id, row in enumerate(minutes_raw, 2):
        key = row["recording"]
        if key not in manifest:
            raise ValueError(f"Minute recording missing from manifest: {key}")
        if key in manifest_errors:
            error_minutes += 1
        if key in recording_dates:
            mid = finite_float(row["mid"])
            if abs(mid - round(mid)) > 1e-9 or int(round(mid)) % 30 != 0:
                raise ValueError(f"Minute midpoint not multiple of 30 s: {key} mid={mid}")
            mkey = (key, row["whale"], mid)
            if mkey in seen_min_keys:
                raise ValueError(f"Duplicate (recording, whale, mid): {mkey}")
            seen_min_keys.add(mkey)
            delay = finite_float(row["ms"])
            if delay >= 26.0:
                pairs_expected = int(row["pairs"])
                es = [(t_i, g_i) for t_i, g_i in echo_book.get((key, row["whale"]), []) if abs(t_i - mid) < 30.0]
                if not es:
                    echo_missing += 1
                else:
                    if len(es) != pairs_expected:
                        echo_pair_mismatch += 1
                    if abs(exact_median([g_i for _, g_i in es]) - delay) > 0.051:
                        echo_median_mismatch += 1
                minutes_by_rec[key].append((minute_id, row["whale"], mid, delay, es))
            else:
                early_minutes += 1

    prop_in_scope = sorted(set(recording_dates) & propeller_keys)
    missed_in_scope = sorted(set(recording_dates) & set(KNOWN_MISSED_PROPELLERS))

    return {
        "plan_sha256": plan_sha,
        "recording_dates": recording_dates,
        "lines_by_rec": lines_by_rec,
        "minutes_by_rec": minutes_by_rec,
        "propeller_keys": propeller_keys,
        "prop_in_scope": prop_in_scope,
        "missed_in_scope": missed_in_scope,
        "midnight_links": midnight_links,
        "manifest_errors": sorted(manifest_errors),
        "error_lines": error_lines,
        "error_minutes": error_minutes,
        "early_minutes": early_minutes,
        "echo_missing": echo_missing,
        "echo_pair_mismatch": echo_pair_mismatch,
        "echo_median_mismatch": echo_median_mismatch,
    }


def evaluate_cohort(
    data: dict,
    excluded_recordings: set[str],
    pooled: bool = False,
    compute_bootstrap: bool = True,
) -> dict:
    recording_dates = data["recording_dates"]
    lines_by_rec = data["lines_by_rec"]
    minutes_by_rec = data["minutes_by_rec"]

    active_recs = sorted(
        k for k in recording_dates
        if k not in excluded_recordings and (lines_by_rec[k] or minutes_by_rec[k])
    )
    recs_by_date: dict[str, list[str]] = defaultdict(list)
    for k in active_recs:
        recs_by_date[recording_dates[k]].append(k)
    dates_sorted = sorted(recs_by_date)

    # Gather adjudicable lines per date group for calibration
    old_by_date: dict[str, list[int]] = defaultdict(list)
    new_by_date: dict[str, list[tuple[float, int]]] = defaultdict(list)
    for d in dates_sorted:
        for rec in recs_by_date[d]:
            for _, finder, _, _, _, score, lbl in lines_by_rec[rec]:
                if lbl != -1:
                    if finder == "old":
                        old_by_date[d].append(lbl)
                    else:
                        new_by_date[d].append((score, lbl))

    cutoffs: dict[str, float | None] = {}
    for d in dates_sorted:
        train_dates = dates_sorted if pooled else [x for x in dates_sorted if x != d]
        tr_old = [lbl for x in train_dates for lbl in old_by_date[x]]
        tr_new = [pair for x in train_dates for pair in new_by_date[x]]
        cutoffs[d] = select_cutoff(tr_old, tr_new)

    abstentions = sum(1 for c in cutoffs.values() if c is None)

    # Issued lines and backing tallies per recording and per date group
    issued_by_rec: dict[str, dict[str, list[tuple[int, float, float, float, float]]]] = {}
    rec_back: dict[str, list[int]] = {}  # [v4_backed, v4_lab, v4_iss, v3_backed, v3_lab, v3_iss]
    for rec in active_recs:
        d = recording_dates[rec]
        cut = cutoffs[d]
        emitted = {"old": [], "new": []}
        b = [0, 0, 0, 0, 0, 0]
        for line_id, finder, mid, ms, way, score, lbl in lines_by_rec[rec]:
            if finder == "old":
                emitted["old"].append((line_id, mid, ms, way, score))
                b[5] += 1
                if lbl >= 0:
                    b[4] += 1
                    if lbl == 1:
                        b[3] += 1
            elif cut is not None and score >= cut:
                emitted["new"].append((line_id, mid, ms, way, score))
                b[2] += 1
                if lbl >= 0:
                    b[1] += 1
                    if lbl == 1:
                        b[0] += 1
        issued_by_rec[rec] = emitted
        rec_back[rec] = b

    # Group eligible reference rows into window centers W = (recording, mid)
    windows_map: dict[tuple[str, float], list[tuple[int, str, float, float, list[tuple[float, float]]]]] = defaultdict(list)
    for rec in active_recs:
        for trow in minutes_by_rec[rec]:
            windows_map[(rec, trow[2])].append(trow)
    window_keys = sorted(windows_map.keys())

    # Evaluate every window across geometries (old, right), shifts (0, +40, -40), finders (new=v4, old=v3)
    win_records: dict[tuple[str, float], dict] = {}
    # For cross-window line reuse tracking
    line_windows_hit: dict[tuple[str, str, str], dict[int, set[tuple[str, float]]]] = {
        (geom, mode, finder): defaultdict(set)
        for geom in ("old", "right")
        for mode in ("many", "1to1")
        for finder in ("new", "old")
    }
    line_windows_hit_parity: dict[tuple[str, str, str, str], dict[int, set[tuple[str, float]]]] = {
        (par, geom, mode, finder): defaultdict(set)
        for par in ("odd", "even")
        for geom in ("old", "right")
        for mode in ("many", "1to1")
        for finder in ("new", "old")
    }

    for wkey in window_keys:
        rec, mid_w = wkey
        targets = windows_map[wkey]
        parity = "odd" if int(round(mid_w)) % 60 == 30 else "even"
        wrec: dict = {
            "rec": rec,
            "date": recording_dates[rec],
            "dep": rec.rsplit("_", 1)[0],
            "mid": mid_w,
            "parity": parity,
            "n_targets": len(targets),
            "target_ids": [t[0] for t in targets],
            "eval": {},
        }
        for geom in ("old", "right"):
            for shift_name, delta in (("0", 0.0), ("up", 40.0), ("dn", -40.0)):
                need_canon = (shift_name == "0")
                for finder in ("new", "old"):
                    res = solve_window(
                        issued_by_rec[rec][finder], targets, geom, delta, need_canonical=need_canon
                    )
                    wrec["eval"][(geom, shift_name, finder)] = res
                    if shift_name == "0":
                        for lid in res["many_used_lines"]:
                            line_windows_hit[(geom, "many", finder)][lid].add(wkey)
                            line_windows_hit_parity[(parity, geom, "many", finder)][lid].add(wkey)
                        for lid in res["canon_used_lines"]:
                            line_windows_hit[(geom, "1to1", finder)][lid].add(wkey)
                            line_windows_hit_parity[(parity, geom, "1to1", finder)][lid].add(wkey)
        win_records[wkey] = wrec

    # Helper to extract per-window hit tuple for a given cell and shift: (n, v4, v3)
    def cell_counts(wrec: dict, cell: str, shift_name: str = "0") -> tuple[int, int, int]:
        geom, mode = cell.split("_")
        key = "many_hits" if mode == "many" else "one_to_one_hits"
        return (
            wrec["n_targets"],
            wrec["eval"][(geom, shift_name, "new")][key],
            wrec["eval"][(geom, shift_name, "old")][key],
        )

    # Aggregate totals across a subset of window keys
    def agg_windows(wlist: list[tuple[str, float]]) -> dict:
        out = {
            "n_windows": len(wlist),
            "n_rows": sum(win_records[w]["n_targets"] for w in wlist),
            "cells": {},
        }
        for cell in CELLS:
            geom, mode = cell.split("_")
            v4_0 = v3_0 = v4_u = v3_u = v4_d = v3_d = 0
            both = v4_only = v3_only = neither = 0
            for w in wlist:
                wr = win_records[w]
                _, a0, b0 = cell_counts(wr, cell, "0")
                _, au, bu = cell_counts(wr, cell, "up")
                _, ad, bd = cell_counts(wr, cell, "dn")
                v4_0 += a0
                v3_0 += b0
                v4_u += au
                v3_u += bu
                v4_d += ad
                v3_d += bd
                tkey = "many_hit_targets" if mode == "many" else "canon_hit_targets"
                s4 = wr["eval"][(geom, "0", "new")][tkey]
                s3 = wr["eval"][(geom, "0", "old")][tkey]
                for tid in wr["target_ids"]:
                    h4 = tid in s4
                    h3 = tid in s3
                    if h4 and h3:
                        both += 1
                    elif h4:
                        v4_only += 1
                    elif h3:
                        v3_only += 1
                    else:
                        neither += 1
            n = out["n_rows"]
            out["cells"][cell] = {
                "n": n,
                "v4_0": v4_0, "v3_0": v3_0,
                "v4_up": v4_u, "v3_up": v3_u,
                "v4_dn": v4_d, "v3_dn": v3_d,
                "gain_pp": 100.0 * (v4_0 - v3_0) / n if n else None,
                "up_diff_pp": 100.0 * (v4_u - v3_u) / n if n else None,
                "dn_diff_pp": 100.0 * (v4_d - v3_d) / n if n else None,
                "net_up_pp": 100.0 * ((v4_0 - v4_u) - (v3_0 - v3_u)) / n if n else None,
                "net_sym_pp": 100.0 * ((v4_0 - 0.5 * (v4_u + v4_d)) - (v3_0 - 0.5 * (v3_u + v3_d))) / n if n else None,
                "both": both, "v4_only": v4_only, "v3_only": v3_only, "neither": neither,
            }
        return out

    # Ambiguity summaries over a subset of windows
    def agg_ambiguity(wlist: list[tuple[str, float]]) -> dict:
        out = {}
        for geom in ("old", "right"):
            for finder in ("new", "old"):
                c = Counter()
                for w in wlist:
                    r = win_records[w]["eval"][(geom, "0", finder)]
                    c["windows"] += 1
                    c["rows"] += r["n_targets"]
                    c["hit_windows"] += int(r["one_to_one_hits"] >= 1)
                    c["loss_windows"] += int(r["loss"] > 0)
                    c["loss_rows"] += r["loss"]
                    c["shared_line_windows"] += int(r["shared_line"])
                    c["ambiguous_matching_windows"] += int(r["ambiguous_matching"])
                    c["ambiguous_target_set_windows"] += int(r["ambiguous_target_set"])
                    c["min_res_tied_windows"] += int(r["min_res_tied"])
                    c["forced_hit"] += r["forced_hit"]
                    c["ambiguous_target"] += r["ambiguous_target"]
                    c["forced_miss"] += r["forced_miss"]
                out[(geom, finder)] = dict(c)
        return out

    single_wins = [w for w in window_keys if win_records[w]["n_targets"] == 1]
    multi_wins = [w for w in window_keys if win_records[w]["n_targets"] >= 2]
    odd_wins = [w for w in window_keys if win_records[w]["parity"] == "odd"]
    even_wins = [w for w in window_keys if win_records[w]["parity"] == "even"]

    # Backing totals
    tot_back = [sum(rec_back[r][i] for r in active_recs) for i in range(6)]
    back_delta = (
        100.0 * (tot_back[0] / tot_back[1] - tot_back[3] / tot_back[4])
        if tot_back[1] and tot_back[4]
        else None
    )

    # Cluster bootstrap helper
    def quantile_ci(values: list[float]) -> tuple[tuple[float, float] | None, int]:
        inv = DRAWS - len(values)
        if not values:
            return None, inv
        ordered = sorted(values)
        n = len(ordered)
        bounds = []
        for p in (0.025, 0.975):
            idx = (n - 1) * p
            lo = math.floor(idx)
            hi = math.ceil(idx)
            bounds.append(ordered[lo] + (idx - lo) * (ordered[hi] - ordered[lo]))
        return (bounds[0], bounds[1]), inv

    def build_cluster_table(unit_keys: list, win_to_unit_idx: dict[tuple[str, float], int], rec_to_unit_idx: dict[str, int] | None):
        """Precompute compact integer arrays per resampling cluster unit."""
        m = len(unit_keys)
        # Per-unit metrics for subsets: all, single, multi, odd, even
        subsets = ("all", "single", "multi", "odd", "even")
        # Store [n_rows] and per cell: [v4_0, v3_0, v4_u, v3_u, v4_d, v3_d]
        sub_n = {s: [0] * m for s in subsets}
        sub_cell = {(s, c): [[0] * m for _ in range(6)] for s in subsets for c in CELLS}

        for w in window_keys:
            ui = win_to_unit_idx.get(w)
            if ui is None:
                continue
            wr = win_records[w]
            tags = ["all", "single" if wr["n_targets"] == 1 else "multi", wr["parity"]]
            nt = wr["n_targets"]
            for s in tags:
                sub_n[s][ui] += nt
            for c in CELLS:
                _, a0, b0 = cell_counts(wr, c, "0")
                _, au, bu = cell_counts(wr, c, "up")
                _, ad, bd = cell_counts(wr, c, "dn")
                for s in tags:
                    arr = sub_cell[(s, c)]
                    arr[0][ui] += a0
                    arr[1][ui] += b0
                    arr[2][ui] += au
                    arr[3][ui] += bu
                    arr[4][ui] += ad
                    arr[5][ui] += bd

        back_arr = None
        if rec_to_unit_idx is not None:
            back_arr = [[0] * m for _ in range(4)]  # v4_b, v4_l, v3_b, v3_l
            for rec in active_recs:
                ui = rec_to_unit_idx[rec]
                rb = rec_back[rec]
                back_arr[0][ui] += rb[0]
                back_arr[1][ui] += rb[1]
                back_arr[2][ui] += rb[3]
                back_arr[3][ui] += rb[4]
        return sub_n, sub_cell, back_arr

    def run_bootstrap_on_units(
        m: int,
        sub_n: dict[str, list[int]],
        sub_cell: dict[tuple[str, str], list[list[int]]],
        back_arr: list[list[int]] | None,
        active_subsets: tuple[str, ...],
        include_decomp: bool = False,
    ) -> dict:
        rng = random.Random(SEED)
        # Collect draw values
        draws_gain = {(s, c): [] for s in active_subsets for c in CELLS}
        draws_net_up = {(s, c): [] for s in active_subsets for c in CELLS}
        draws_net_sym = {(s, c): [] for s in active_subsets for c in CELLS}
        draws_back: list[float] = []
        decomp_keys = (
            ("geom_under_many", "right_many", "old_many"),
            ("geom_under_1to1", "right_1to1", "old_1to1"),
            ("assign_under_old", "old_1to1", "old_many"),
            ("assign_under_right", "right_1to1", "right_many"),
            ("combined", "right_1to1", "old_many"),
        )
        draws_decomp = {k: [] for k, _, _ in decomp_keys} if include_decomp else {}

        # Pre-index non-zero indices per subset to speed up exact integer summation
        nz_sub = {s: [i for i in range(m) if sub_n[s][i] > 0] for s in active_subsets}
        nz_back = [i for i in range(m) if back_arr and (back_arr[1][i] > 0 or back_arr[3][i] > 0)] if back_arr else []

        for _ in range(DRAWS):
            w = [0] * m
            for _j in range(m):
                w[rng.randrange(m)] += 1

            # Evaluate each requested subset
            all_gains = {}
            for s in active_subsets:
                nz = nz_sub[s]
                sn = sub_n[s]
                n_sum = 0
                for i in nz:
                    wi = w[i]
                    if wi:
                        n_sum += wi * sn[i]
                if n_sum == 0:
                    continue
                for c in CELLS:
                    arr = sub_cell[(s, c)]
                    a0 = b0 = au = bu = ad = bd = 0
                    c0, c1, c2, c3, c4, c5 = arr
                    for i in nz:
                        wi = w[i]
                        if wi:
                            a0 += wi * c0[i]
                            b0 += wi * c1[i]
                            au += wi * c2[i]
                            bu += wi * c3[i]
                            ad += wi * c4[i]
                            bd += wi * c5[i]
                    g = 100.0 * (a0 - b0) / n_sum
                    draws_gain[(s, c)].append(g)
                    draws_net_up[(s, c)].append(100.0 * ((a0 - au) - (b0 - bu)) / n_sum)
                    draws_net_sym[(s, c)].append(
                        100.0 * ((a0 - 0.5 * (au + ad)) - (b0 - 0.5 * (bu + bd))) / n_sum
                    )
                    if s == "all" and include_decomp:
                        all_gains[c] = g

            if include_decomp and len(all_gains) == len(CELLS):
                for dk, c_hi, c_lo in decomp_keys:
                    draws_decomp[dk].append(all_gains[c_hi] - all_gains[c_lo])

            if back_arr is not None:
                v4b = v4l = v3b = v3l = 0
                b0, b1, b2, b3 = back_arr
                for i in nz_back:
                    wi = w[i]
                    if wi:
                        v4b += wi * b0[i]
                        v4l += wi * b1[i]
                        v3b += wi * b2[i]
                        v3l += wi * b3[i]
                if v4l and v3l:
                    draws_back.append(100.0 * (v4b / v4l - v3b / v3l))

        res = {
            "gain": {k: quantile_ci(v) for k, v in draws_gain.items()},
            "net_up": {k: quantile_ci(v) for k, v in draws_net_up.items()},
            "net_sym": {k: quantile_ci(v) for k, v in draws_net_sym.items()},
        }
        if back_arr is not None:
            res["backing"] = quantile_ci(draws_back)
        if include_decomp:
            res["decomp"] = {k: quantile_ci(v) for k, v in draws_decomp.items()}
        return res

    boot = {}
    if compute_bootstrap:
        # 1. Primary: UTC date-group cluster bootstrap (matches #5251 exact index stream)
        d_idx = {d: i for i, d in enumerate(dates_sorted)}
        w_to_d = {w: d_idx[win_records[w]["date"]] for w in window_keys}
        r_to_d = {r: d_idx[recording_dates[r]] for r in active_recs}
        sn, sc, ba = build_cluster_table(dates_sorted, w_to_d, r_to_d)
        boot["date"] = run_bootstrap_on_units(
            len(dates_sorted), sn, sc, ba, ("all", "single", "multi", "odd", "even"), include_decomp=True
        )

        # 2. Secondary cluster: recording-level cluster bootstrap
        r_idx = {r: i for i, r in enumerate(active_recs)}
        w_to_r = {w: r_idx[win_records[w]["rec"]] for w in window_keys}
        r_to_r = {r: r_idx[r] for r in active_recs}
        sn, sc, ba = build_cluster_table(active_recs, w_to_r, r_to_r)
        boot["rec"] = run_bootstrap_on_units(
            len(active_recs), sn, sc, ba, ("all", "single", "multi", "odd", "even"), include_decomp=False
        )

        # 3. Anti-conservative reference (NO VOTE): naive window-center bootstrap
        # Overall (all window centers)
        w_idx_all = {w: i for i, w in enumerate(window_keys)}
        sn, sc, _ = build_cluster_table(window_keys, w_idx_all, None)
        b_win_all = run_bootstrap_on_units(len(window_keys), sn, sc, None, ("all",), include_decomp=False)
        # Single-target stratum (resampling single-target window centers only)
        w_idx_s = {w: i for i, w in enumerate(single_wins)}
        sn_s, sc_s, _ = build_cluster_table(single_wins, w_idx_s, None)
        b_win_s = run_bootstrap_on_units(len(single_wins), sn_s, sc_s, None, ("single",), include_decomp=False)
        # Multi-target stratum (resampling multi-target window centers only)
        w_idx_m = {w: i for i, w in enumerate(multi_wins)}
        sn_m, sc_m, _ = build_cluster_table(multi_wins, w_idx_m, None)
        b_win_m = run_bootstrap_on_units(len(multi_wins), sn_m, sc_m, None, ("multi",), include_decomp=False)

        boot["win"] = {
            "gain": {**b_win_all["gain"], **b_win_s["gain"], **b_win_m["gain"]},
            "net_up": {**b_win_all["net_up"], **b_win_s["net_up"], **b_win_m["net_up"]},
            "net_sym": {**b_win_all["net_sym"], **b_win_s["net_sym"], **b_win_m["net_sym"]},
        }

    # Multiplicity breakdown (k=1, k=2, k=3, k>=4)
    mult_buckets = {
        "k1": [w for w in window_keys if win_records[w]["n_targets"] == 1],
        "k2": [w for w in window_keys if win_records[w]["n_targets"] == 2],
        "k3": [w for w in window_keys if win_records[w]["n_targets"] == 3],
        "k4plus": [w for w in window_keys if win_records[w]["n_targets"] >= 4],
    }

    # Per-deployment breakdown
    dep_summary = {}
    for dep in sorted(VOTE_DEPLOYMENTS):
        dw = [w for w in window_keys if win_records[w]["dep"] == dep]
        dep_summary[dep] = {
            "agg": agg_windows(dw),
            "multi_windows": sum(1 for w in dw if win_records[w]["n_targets"] >= 2),
            "amb": agg_ambiguity(dw),
        }

    # Dominant date group (most eligible reference rows, tie-broken by earliest date)
    rows_per_date = Counter()
    for w in window_keys:
        rows_per_date[win_records[w]["date"]] += win_records[w]["n_targets"]
    dominant_date = min(dates_sorted, key=lambda d: (-rows_per_date[d], d))

    # Cross-window line reuse stats
    reuse_stats = {}
    for (geom, mode, finder), lmap in line_windows_hit.items():
        n_hit = len(lmap)
        n_multi = sum(1 for ws in lmap.values() if len(ws) >= 2)
        reuse_stats[(geom, mode, finder)] = (n_hit, n_multi, (100.0 * n_multi / n_hit) if n_hit else 0.0)
    parity_reuse_max = max(
        (sum(1 for ws in lmap.values() if len(ws) >= 2) for lmap in line_windows_hit_parity.values()),
        default=0,
    )

    return {
        "dates_sorted": dates_sorted,
        "n_dates": len(dates_sorted),
        "n_dates_with_minutes": sum(1 for d in dates_sorted if rows_per_date[d] > 0),
        "n_active_recs": len(active_recs),
        "abstentions": abstentions,
        "dominant_date": dominant_date,
        "dominant_date_rows": rows_per_date[dominant_date],
        "backing": {
            "v4_backed": tot_back[0], "v4_labelled": tot_back[1], "v4_issued": tot_back[2],
            "v4_unadj": tot_back[2] - tot_back[1],
            "v3_backed": tot_back[3], "v3_labelled": tot_back[4], "v3_issued": tot_back[5],
            "v3_unadj": tot_back[5] - tot_back[4],
            "delta_pp": back_delta,
        },
        "all": agg_windows(window_keys),
        "single": agg_windows(single_wins),
        "multi": agg_windows(multi_wins),
        "odd": agg_windows(odd_wins),
        "even": agg_windows(even_wins),
        "mult": {k: agg_windows(v) for k, v in mult_buckets.items()},
        "amb_all": agg_ambiguity(window_keys),
        "amb_single": agg_ambiguity(single_wins),
        "amb_multi": agg_ambiguity(multi_wins),
        "dep": dep_summary,
        "reuse": reuse_stats,
        "parity_reuse_max": parity_reuse_max,
        "boot": boot,
    }


# ---------------------------------------------------------------------------
# Built-in Synthetic Self-Tests
# ---------------------------------------------------------------------------

def run_self_tests() -> None:
    # 1. Cutoff non-leakage test (exact #5251 synthetic property)
    tr_old = [1] * 15 + [0] * 5
    tr_new = [(2.0, 1)] * 20 + [(1.0, 0)] * 20
    held_old = [1] * 30 + [0] * 10
    assert select_cutoff(tr_old, tr_new) == 2.0
    assert select_cutoff(tr_old + held_old, tr_new + [(1.0, 1)] * 40) == 1.0
    assert select_cutoff(tr_old + held_old, tr_new + [(1.0, 0)] * 40) == 2.0
    assert select_cutoff(tr_old[:19], tr_new) is None

    # 2. Synthetic bipartite ambiguity tests
    # Case A: 1 line covers 2 whales -> many=2, 1to1=1, loss=1, ambiguous_matching=True,
    # ambiguous_target_set=True, both targets ambiguous_target, forced_hit=0.
    lines_a = [(10, 60.0, 101.0, 0.0, 5.0)]
    targets_a = [
        (2, "0", 60.0, 100.0, [(55.0, 100.0), (65.0, 100.0)]),
        (3, "1", 60.0, 101.0, [(55.0, 101.0), (65.0, 101.0)]),
    ]
    ra = solve_window(lines_a, targets_a, "right", 0.0)
    assert ra["many_hits"] == 2 and ra["one_to_one_hits"] == 1 and ra["loss"] == 1
    assert ra["shared_line"] and ra["ambiguous_matching"] and ra["ambiguous_target_set"]
    assert ra["forced_hit"] == 0 and ra["ambiguous_target"] == 2 and ra["forced_miss"] == 0
    assert not ra["min_res_tied"] and ra["canon_hit_targets"] == {2}

    # Case B: 2 lines x 2 whales K_{2,2} -> many=2, 1to1=2, loss=0, swap-cycle ambiguity!
    # ambiguous_matching=True, ambiguous_target_set=False, forced_hit=2.
    lines_b = [
        (10, 60.0, 101.0, 0.0, 5.0),
        (11, 60.0, 101.5, 0.0, 4.0),
    ]
    rb = solve_window(lines_b, targets_a, "right", 0.0)
    assert rb["many_hits"] == 2 and rb["one_to_one_hits"] == 2 and rb["loss"] == 0
    assert rb["ambiguous_matching"] and not rb["ambiguous_target_set"]
    assert rb["forced_hit"] == 2 and rb["ambiguous_target"] == 0
    # Residuals: (L10,T2)=0.0, (L10,T3)=1.0, (L11,T2)=0.5, (L11,T3)=0.5 -> {(L10,T2),(L11,T3)}=0.5 vs {(L10,T3),(L11,T2)}=1.5
    assert not rb["min_res_tied"]

    # Case C: Exact residual tie in K_{2,2} (identical lines at ms=101.5, different scores)
    lines_c = [
        (10, 60.0, 101.5, 0.0, 3.0),
        (11, 60.0, 101.5, 0.0, 9.0),
    ]
    rc = solve_window(lines_c, targets_a, "right", 0.0)
    assert rc["one_to_one_hits"] == 2 and rc["ambiguous_matching"] and rc["min_res_tied"]
    assert rc["canon_hit_targets"] == {2, 3}

    # Case D: Per-echo slope distinguishes old vs right geometry!
    lines_d = [(20, 60.0, 101.0, 1.0, 5.0)]
    targets_d = [(4, "0", 60.0, 85.0, [(40.0, 80.0), (45.0, 85.0), (50.0, 90.0)])]
    rd_old = solve_window(lines_d, targets_d, "old", 0.0)
    rd_right = solve_window(lines_d, targets_d, "right", 0.0)
    assert rd_old["many_hits"] == 0 and rd_right["many_hits"] == 1

    # Case E: Residual-tie counterexample (edge-union trap: combining edges from two
    # distinct optimal-residual matchings yields higher score 20 but residual 4 > 3).
    # Must enforce full-matching sum_residual <= 3 ms and pick lexicographic ((2, 2), (3, 3)).
    astra_targets = [
        (2, "0", 60.0, 100.0, [(float(t), 100.0) for t in range(52, 61)]),
        (3, "1", 60.0, 102.0, [(float(t), 102.0) for t in range(52, 61)]),
    ]
    astra_lines = [
        (2, 60.0, 99.0, 0.0, 10.0),
        (3, 60.0, 102.0, 0.0, 1.0),
        (4, 60.0, 105.0, 0.0, 10.0),
    ]
    for geom in ("old", "right"):
        re_res = solve_window(astra_lines, astra_targets, geom, 0.0, need_canonical=True)
        assert re_res["one_to_one_hits"] == 2
        assert re_res["min_res_tied"] is True
        assert re_res["canon_pairs"] == ((2, 2), (3, 3)), f"Failed Astra counterexample ({geom}): {re_res['canon_pairs']}"

    # Case F: Asymmetric-score variant of Case E (L4 score=12 -> M2 has score 13 > 11 at res=3;
    # M3 still violates residual budget 4 > 3, so canonical must switch to ((2, 3), (3, 4))).
    astra_lines_asym = [
        (2, 60.0, 99.0, 0.0, 10.0),
        (3, 60.0, 102.0, 0.0, 1.0),
        (4, 60.0, 105.0, 0.0, 12.0),
    ]
    for geom in ("old", "right"):
        rf_res = solve_window(astra_lines_asym, astra_targets, geom, 0.0, need_canonical=True)
        assert rf_res["one_to_one_hits"] == 2
        assert rf_res["min_res_tied"] is True
        assert rf_res["canon_pairs"] == ((2, 3), (3, 4)), f"Failed asymmetric variant ({geom}): {rf_res['canon_pairs']}"

    # Case F2: Strict 1e-9 boundary tests with binary-exact delta = 1100 * 2**-40 (> 1e-9).
    delta = 1100 * 2**-40
    assert delta > 1e-9
    b1_targets = [
        (2, "0", 60.0, 100.0, [(float(t), 100.0) for t in range(52, 61)]),
        (3, "1", 60.0, 120.0, [(float(t), 120.0) for t in range(52, 61)]),
    ]
    b1_lines = [
        (2, 60.0, 101.0, 0.0, 1.0),
        (3, 60.0, 101.0, 0.0, 2.0),
        (4, 60.0, 101.0 + delta, 0.0, 10.0),
        (5, 60.0, 121.0, 0.0, 5.0),
    ]
    b2_targets = [(2, "0", 60.0, 100.0, [(float(t), 100.0) for t in range(52, 61)])]
    b2_lines = [
        (2, 60.0, 101.0, 0.0, 1.0),
        (3, 60.0, 101.0, 0.0, 1.0 + delta),
    ]
    for geom in ("old", "right"):
        r_b1 = solve_window(b1_lines, b1_targets, geom, 0.0, need_canonical=True)
        assert r_b1["one_to_one_hits"] == 2 and r_b1["min_res_tied"] is True
        assert r_b1["canon_pairs"] == ((2, 3), (3, 5)), f"Boundary test 1 failed ({geom}): {r_b1['canon_pairs']}"
        r_b2 = solve_window(b2_lines, b2_targets, geom, 0.0, need_canonical=True)
        assert r_b2["one_to_one_hits"] == 1 and r_b2["min_res_tied"] is True
        assert r_b2["canon_pairs"] == ((2, 3),), f"Boundary test 2 failed ({geom}): {r_b2['canon_pairs']}"

    # Case G: Fail-closed baseline gate check rejects perturbed #5251 values.
    good_probe = {
        "prop_recs": 6, "prop_lines": 745, "prop_mins": 3, "missed_props": 0,
        "dates": 108, "dates_with_min": 49, "active_recs": 115, "abstentions": 0,
        "win_total": 429, "win_single": 298, "win_multi": 131,
        "n": 736, "v4": 333, "v3": 236, "gain_str": "+13.179",
        "both": 196, "v4_only": 137, "v3_only": 40, "neither": 363,
        "ci_lo": "+6.194", "ci_hi": "+22.240", "ci_inv": 0,
        "bk_v4_b": 1003, "bk_v4_l": 1410, "bk_v4_i": 2178,
        "bk_v3_b": 561, "bk_v3_l": 791, "bk_v3_i": 1078,
        "bk_delta_str": "+0.212", "bk_ci_lo": "-4.024", "bk_ci_hi": "+4.365", "bk_ci_inv": 0,
        "dom_date": "20190616", "nd_n": 649, "nd_v4": 290, "nd_v3": 194, "nd_gain_str": "+14.792",
        "nd_bk_v4_b": 956, "nd_bk_v4_l": 1344, "nd_bk_v3_b": 520, "nd_bk_v3_l": 734, "nd_bk_delta_str": "+0.286",
    }
    assert check_baseline_5251_probe(good_probe) == []
    bad_probe = dict(good_probe, v4=332)
    assert len(check_baseline_5251_probe(bad_probe)) > 0


def check_baseline_5251_probe(p: dict) -> list[str]:
    """Return list of exact #5251 reproduction gate failures (empty iff 100% exact match)."""
    expected = {
        "prop_recs": 6, "prop_lines": 745, "prop_mins": 3, "missed_props": 0,
        "dates": 108, "dates_with_min": 49, "active_recs": 115, "abstentions": 0,
        "win_total": 429, "win_single": 298, "win_multi": 131,
        "n": 736, "v4": 333, "v3": 236, "gain_str": "+13.179",
        "both": 196, "v4_only": 137, "v3_only": 40, "neither": 363,
        "ci_lo": "+6.194", "ci_hi": "+22.240", "ci_inv": 0,
        "bk_v4_b": 1003, "bk_v4_l": 1410, "bk_v4_i": 2178,
        "bk_v3_b": 561, "bk_v3_l": 791, "bk_v3_i": 1078,
        "bk_delta_str": "+0.212", "bk_ci_lo": "-4.024", "bk_ci_hi": "+4.365", "bk_ci_inv": 0,
        "dom_date": "20190616", "nd_n": 649, "nd_v4": 290, "nd_v3": 194, "nd_gain_str": "+14.792",
        "nd_bk_v4_b": 956, "nd_bk_v4_l": 1344, "nd_bk_v3_b": 520, "nd_bk_v3_l": 734, "nd_bk_delta_str": "+0.286",
    }
    return [f"{k}: got {p.get(k)!r}, expected {v!r}" for k, v in expected.items() if p.get(k) != v]


def verify_baseline_5251_gate(data: dict) -> None:
    """Strictly evaluate ONLY the published #5251 old_many + backing baseline and #5447
    echo integrity gate BEFORE any new cell (old_1to1, right_*, +/-40 ms) is computed.
    Stops immediately (fail-closed) on any discrepancy.
    """
    if data["echo_missing"] != 0 or data["echo_pair_mismatch"] != 0 or data["echo_median_mismatch"] != 0:
        raise SystemExit(
            f"INCONCLUSIVE: #5447 echo integrity gate failed "
            f"(missing={data['echo_missing']}, pair_mismatch={data['echo_pair_mismatch']}, "
            f"median_mismatch={data['echo_median_mismatch']})"
        )

    def score_old_many_only(excluded: set[str], with_boot: bool) -> dict:
        rec_dates = data["recording_dates"]
        lines_by_rec = data["lines_by_rec"]
        mins_by_rec = data["minutes_by_rec"]
        active = sorted(k for k in rec_dates if k not in excluded and (lines_by_rec[k] or mins_by_rec[k]))
        by_d: dict[str, list[str]] = defaultdict(list)
        for k in active:
            by_d[rec_dates[k]].append(k)
        dates = sorted(by_d)
        old_d: dict[str, list[int]] = defaultdict(list)
        new_d: dict[str, list[tuple[float, int]]] = defaultdict(list)
        for d in dates:
            for k in by_d[d]:
                for _, f, _, _, _, sc, lb in lines_by_rec[k]:
                    if lb != -1:
                        if f == "old":
                            old_d[d].append(lb)
                        else:
                            new_d[d].append((sc, lb))

        tallies = {}
        abst = 0
        win_counts: Counter = Counter()
        for d in dates:
            tr_o = [x for y in dates if y != d for x in old_d[y]]
            tr_n = [x for y in dates if y != d for x in new_d[y]]
            cut = select_cutoff(tr_o, tr_n)
            if cut is None:
                abst += 1
            st = Counter()
            for k in by_d[d]:
                em = {"old": [], "new": []}
                for lid, f, mid, ms, way, sc, lb in lines_by_rec[k]:
                    if f == "old" or (cut is not None and sc >= cut):
                        em[f].append((mid, ms, way))
                        st[f"{f}_i"] += 1
                        if lb >= 0:
                            st[f"{f}_l"] += 1
                            if lb == 1:
                                st[f"{f}_b"] += 1
                for _, _, mid_t, ms_t, _ in mins_by_rec[k]:
                    win_counts[(k, mid_t)] += 1
                    o = any(abs(mid_t - lm) <= 20.0 and abs(lms + lway * (mid_t - lm) - 1.0 - ms_t) < 4.0
                            for lm, lms, lway in em["old"])
                    n = any(abs(mid_t - lm) <= 20.0 and abs(lms + lway * (mid_t - lm) - 1.0 - ms_t) < 4.0
                            for lm, lms, lway in em["new"])
                    st["n"] += 1
                    st["v3"] += int(o)
                    st["v4"] += int(n)
                    st["both" if (o and n) else "v4_only" if n else "v3_only" if o else "neither"] += 1
            tallies[d] = st

        tot = Counter()
        for st in tallies.values():
            tot.update(st)
        dom = min(dates, key=lambda d: (-tallies[d]["n"], d))
        ci_g = ci_b = None
        inv_g = inv_b = 0
        if with_boot:
            rng = random.Random(SEED)
            arr = [tallies[d] for d in dates]
            m = len(arr)
            gs: list[float] = []
            bs: list[float] = []
            for _ in range(DRAWS):
                sn = sv4 = sv3 = b4 = l4 = b3 = l3 = 0
                for _j in range(m):
                    s = arr[rng.randrange(m)]
                    sn += s["n"]; sv4 += s["v4"]; sv3 += s["v3"]
                    b4 += s["new_b"]; l4 += s["new_l"]; b3 += s["old_b"]; l3 += s["old_l"]
                if sn:
                    gs.append(100.0 * (sv4 - sv3) / sn)
                if l4 and l3:
                    bs.append(100.0 * (b4 / l4 - b3 / l3))

            def q95(vs: list[float]) -> tuple[tuple[float, float] | None, int]:
                inv = DRAWS - len(vs)
                if not vs:
                    return None, inv
                sv = sorted(vs)
                out = []
                for p in (0.025, 0.975):
                    idx = (len(sv) - 1) * p
                    lo, hi = math.floor(idx), math.ceil(idx)
                    out.append(sv[lo] + (idx - lo) * (sv[hi] - sv[lo]))
                return (out[0], out[1]), inv

            ci_g, inv_g = q95(gs)
            ci_b, inv_b = q95(bs)

        return {
            "dates": len(dates),
            "dates_with_min": sum(1 for st in tallies.values() if st["n"] > 0),
            "active_recs": len(active),
            "abstentions": abst,
            "win_total": len(win_counts),
            "win_single": sum(1 for c in win_counts.values() if c == 1),
            "win_multi": sum(1 for c in win_counts.values() if c >= 2),
            "tot": tot,
            "dom": dom,
            "ci_g": ci_g, "inv_g": inv_g,
            "ci_b": ci_b, "inv_b": inv_b,
        }

    b_main = score_old_many_only(data["propeller_keys"], with_boot=True)
    dom_date = b_main["dom"]
    dom_recs = {k for k, d in data["recording_dates"].items() if d == dom_date}
    b_nd = score_old_many_only(data["propeller_keys"] | dom_recs, with_boot=False)
    tm = b_main["tot"]
    tn = b_nd["tot"]

    gain_m = 100.0 * (tm["v4"] - tm["v3"]) / tm["n"] if tm["n"] else None
    back_m = 100.0 * (tm["new_b"] / tm["new_l"] - tm["old_b"] / tm["old_l"]) if (tm["new_l"] and tm["old_l"]) else None
    gain_nd = 100.0 * (tn["v4"] - tn["v3"]) / tn["n"] if tn["n"] else None
    back_nd = 100.0 * (tn["new_b"] / tn["new_l"] - tn["old_b"] / tn["old_l"]) if (tn["new_l"] and tn["old_l"]) else None

    probe = {
        "prop_recs": len(data["prop_in_scope"]),
        "prop_lines": sum(len(data["lines_by_rec"][k]) for k in data["prop_in_scope"]),
        "prop_mins": sum(len(data["minutes_by_rec"][k]) for k in data["prop_in_scope"]),
        "missed_props": len(data["missed_in_scope"]),
        "dates": b_main["dates"],
        "dates_with_min": b_main["dates_with_min"],
        "active_recs": b_main["active_recs"],
        "abstentions": b_main["abstentions"],
        "win_total": b_main["win_total"],
        "win_single": b_main["win_single"],
        "win_multi": b_main["win_multi"],
        "n": tm["n"], "v4": tm["v4"], "v3": tm["v3"],
        "gain_str": fmt_signed(gain_m),
        "both": tm["both"], "v4_only": tm["v4_only"], "v3_only": tm["v3_only"], "neither": tm["neither"],
        "ci_lo": fmt_signed(b_main["ci_g"][0]) if b_main["ci_g"] else "NA",
        "ci_hi": fmt_signed(b_main["ci_g"][1]) if b_main["ci_g"] else "NA",
        "ci_inv": b_main["inv_g"],
        "bk_v4_b": tm["new_b"], "bk_v4_l": tm["new_l"], "bk_v4_i": tm["new_i"],
        "bk_v3_b": tm["old_b"], "bk_v3_l": tm["old_l"], "bk_v3_i": tm["old_i"],
        "bk_delta_str": fmt_signed(back_m),
        "bk_ci_lo": fmt_signed(b_main["ci_b"][0]) if b_main["ci_b"] else "NA",
        "bk_ci_hi": fmt_signed(b_main["ci_b"][1]) if b_main["ci_b"] else "NA",
        "bk_ci_inv": b_main["inv_b"],
        "dom_date": dom_date,
        "nd_n": tn["n"], "nd_v4": tn["v4"], "nd_v3": tn["v3"],
        "nd_gain_str": fmt_signed(gain_nd),
        "nd_bk_v4_b": tn["new_b"], "nd_bk_v4_l": tn["new_l"],
        "nd_bk_v3_b": tn["old_b"], "nd_bk_v3_l": tn["old_l"],
        "nd_bk_delta_str": fmt_signed(back_nd),
    }
    diffs = check_baseline_5251_probe(probe)
    if diffs:
        raise SystemExit("INCONCLUSIVE: #5251 baseline reproduction gate failed before new scoring: " + "; ".join(diffs))


# ---------------------------------------------------------------------------
# Formatting helpers and Summary Builder
# ---------------------------------------------------------------------------

def fmt_signed(x: float | None) -> str:
    return "NA" if x is None else f"{x:+.3f}"


def fmt_pct(num: int, den: int) -> str:
    return "NA" if den == 0 else f"{100.0 * num / den:.3f}"


def fmt_ci(pair: tuple[tuple[float, float] | None, int]) -> str:
    bounds, inv = pair
    if bounds is None:
        return f"NA (inv={inv})"
    return f"[{bounds[0]:+.3f}, {bounds[1]:+.3f}] (inv={inv})"


def ci_width(pair: tuple[tuple[float, float] | None, int]) -> float | None:
    bounds, _ = pair
    if bounds is None:
        return None
    return bounds[1] - bounds[0]


def build_summary(data_dir: Path | None) -> str:
    run_self_tests()
    data = load_all_inputs(data_dir)

    # Hard pre-scoring gate: verify #5447 echo integrity and exact #5251 old_many reproduction
    # BEFORE evaluating any new cell (old_1to1, right_many, right_1to1, +/-40 ms).
    verify_baseline_5251_gate(data)

    # 1. Primary screened cohort (propeller exclusions active)
    screened = evaluate_cohort(data, data["propeller_keys"], pooled=False, compute_bootstrap=True)

    # 2. Dominant UTC date group removed with strict out-of-fold cutoff refit
    dom_date = screened["dominant_date"]
    dom_recs = {k for k, d in data["recording_dates"].items() if d == dom_date}
    no_dom = evaluate_cohort(data, data["propeller_keys"] | dom_recs, pooled=False, compute_bootstrap=True)

    # 3. Secondary context: unscreened date-held and screened pooled
    unscreened = evaluate_cohort(data, set(), pooled=False, compute_bootstrap=True)
    pooled = evaluate_cohort(data, data["propeller_keys"], pooled=True, compute_bootstrap=False)

    # Re-confirm exact consistency between full cohort old_many and the pre-scoring baseline gate
    om = screened["all"]["cells"]["old_many"]
    om_ci, om_inv = screened["boot"]["date"]["gain"][("all", "old_many")]
    bk = screened["backing"]
    bk_ci, bk_inv = screened["boot"]["date"]["backing"]
    nd_om = no_dom["all"]["cells"]["old_many"]
    nd_bk = no_dom["backing"]

    full_probe = {
        "prop_recs": len(data["prop_in_scope"]),
        "prop_lines": sum(len(data["lines_by_rec"][k]) for k in data["prop_in_scope"]),
        "prop_mins": sum(len(data["minutes_by_rec"][k]) for k in data["prop_in_scope"]),
        "missed_props": len(data["missed_in_scope"]),
        "dates": screened["n_dates"],
        "dates_with_min": screened["n_dates_with_minutes"],
        "active_recs": screened["n_active_recs"],
        "abstentions": screened["abstentions"],
        "win_total": screened["all"]["n_windows"],
        "win_single": screened["single"]["n_windows"],
        "win_multi": screened["multi"]["n_windows"],
        "n": om["n"], "v4": om["v4_0"], "v3": om["v3_0"],
        "gain_str": fmt_signed(om["gain_pp"]),
        "both": om["both"], "v4_only": om["v4_only"], "v3_only": om["v3_only"], "neither": om["neither"],
        "ci_lo": fmt_signed(om_ci[0]) if om_ci else "NA",
        "ci_hi": fmt_signed(om_ci[1]) if om_ci else "NA",
        "ci_inv": om_inv,
        "bk_v4_b": bk["v4_backed"], "bk_v4_l": bk["v4_labelled"], "bk_v4_i": bk["v4_issued"],
        "bk_v3_b": bk["v3_backed"], "bk_v3_l": bk["v3_labelled"], "bk_v3_i": bk["v3_issued"],
        "bk_delta_str": fmt_signed(bk["delta_pp"]),
        "bk_ci_lo": fmt_signed(bk_ci[0]) if bk_ci else "NA",
        "bk_ci_hi": fmt_signed(bk_ci[1]) if bk_ci else "NA",
        "bk_ci_inv": bk_inv,
        "dom_date": dom_date,
        "nd_n": nd_om["n"], "nd_v4": nd_om["v4_0"], "nd_v3": nd_om["v3_0"],
        "nd_gain_str": fmt_signed(nd_om["gain_pp"]),
        "nd_bk_v4_b": nd_bk["v4_backed"], "nd_bk_v4_l": nd_bk["v4_labelled"],
        "nd_bk_v3_b": nd_bk["v3_backed"], "nd_bk_v3_l": nd_bk["v3_labelled"],
        "nd_bk_delta_str": fmt_signed(nd_bk["delta_pp"]),
    }
    baseline_pass = len(check_baseline_5251_probe(full_probe)) == 0
    if not baseline_pass:
        raise SystemExit("INCONCLUSIVE: full-cohort old_many diverged from pre-scoring #5251 gate")

    echo_integrity_pass = (
        data["echo_missing"] == 0
        and data["echo_pair_mismatch"] == 0
        and data["echo_median_mismatch"] == 0
    )

    # Primary verdicts on right_1to1
    r1 = screened["all"]["cells"]["right_1to1"]
    r1_date_ci, r1_date_inv = screened["boot"]["date"]["gain"][("all", "right_1to1")]
    r1_net_ci, r1_net_inv = screened["boot"]["date"]["net_up"][("all", "right_1to1")]
    r1_rec_ci, r1_rec_inv = screened["boot"]["rec"]["gain"][("all", "right_1to1")]
    nd_r1 = no_dom["all"]["cells"]["right_1to1"]

    adequacy_ok = (
        baseline_pass
        and echo_integrity_pass
        and screened["n_dates_with_minutes"] >= 20
        and screened["abstentions"] == 0
        and no_dom["abstentions"] == 0
        and max(r1_date_inv, r1_net_inv, r1_rec_inv, bk_inv) <= 500
    )

    gate_raw_date = r1_date_ci is not None and r1_date_ci[0] > 0.0
    gate_net_date = r1_net_ci is not None and r1_net_ci[0] > 0.0
    gate_raw_rec = r1_rec_ci is not None and r1_rec_ci[0] > 0.0
    gate_no_dom = (
        nd_r1["gain_pp"] is not None and nd_r1["gain_pp"] > 0.0
        and nd_r1["net_up_pp"] is not None and nd_r1["net_up_pp"] > 0.0
    )
    gate_back_date = bk_ci is not None and bk_ci[0] > -3.0
    gate_back_no_dom = nd_bk["delta_pp"] is not None and nd_bk["delta_pp"] > -3.0

    if not adequacy_ok:
        match_verdict = "INCONCLUSIVE"
        joint_verdict = "INCONCLUSIVE"
    else:
        if gate_raw_date and gate_net_date and gate_raw_rec and gate_no_dom:
            match_verdict = "MATCH_GAIN_SURVIVES"
        elif (r1_date_ci is not None and r1_date_ci[1] <= 0.0) or (
            r1_net_ci is not None and r1_net_ci[1] <= 0.0
        ):
            match_verdict = "MATCH_GAIN_FAILS"
        else:
            match_verdict = "MATCH_GAIN_MIXED"

        if match_verdict == "MATCH_GAIN_SURVIVES" and gate_back_date and gate_back_no_dom:
            joint_verdict = "ADVANTAGE"
        elif match_verdict == "MATCH_GAIN_FAILS" or (bk_ci is not None and bk_ci[1] <= -3.0):
            joint_verdict = "AGAINST_ADVANTAGE"
        else:
            joint_verdict = "INCONCLUSIVE"

    lines: list[str] = []
    add = lines.append

    add("[PROVENANCE]")
    add(f"PLAN_SHA256={data['plan_sha256']}")
    add(f"INPUT_SHA256_VERIFIED={len(PINNED_INPUTS)}/{len(PINNED_INPUTS)} PASS")
    add("SELF_TEST=PASS")
    add(f"BOOTSTRAP_SEED={SEED} DRAWS={DRAWS}")

    add("")
    add("[COHORT_AND_INTEGRITY]")
    add(f"MANIFEST_ERRORS recordings={len(data['manifest_errors'])} lines={data['error_lines']} minutes={data['error_minutes']}")
    add(f"MIDNIGHT_LINKS={','.join(data['midnight_links']) or 'none'}")
    add(
        f"PROPELLER_EXCLUSIONS recordings={len(data['prop_in_scope'])} "
        f"lines={sum(len(data['lines_by_rec'][k]) for k in data['prop_in_scope'])} "
        f"minutes={sum(len(data['minutes_by_rec'][k]) for k in data['prop_in_scope'])}"
    )
    add(f"PROPELLER_KEYS={','.join(data['prop_in_scope'])}")
    add(f"KNOWN_MISSED_PROPELLERS_IN_SCOPE={len(data['missed_in_scope'])}")
    add(f"MINUTES_BELOW_26MS_DROPPED={data['early_minutes']}")
    add(
        f"ECHO_INTEGRITY missing={data['echo_missing']} pair_mismatch={data['echo_pair_mismatch']} "
        f"median_mismatch={data['echo_median_mismatch']} status={'PASS' if echo_integrity_pass else 'FAIL'}"
    )
    add(
        f"SCREENED_COHORT dates={screened['n_dates']} dates_with_minutes={screened['n_dates_with_minutes']} "
        f"active_recordings={screened['n_active_recs']} abstentions={screened['abstentions']} "
        f"rows={screened['all']['n_rows']}"
    )
    add(
        f"WINDOW_CENTERS total={screened['all']['n_windows']} single={screened['single']['n_windows']} "
        f"multi={screened['multi']['n_windows']} single_rows={screened['single']['n_rows']} "
        f"multi_rows={screened['multi']['n_rows']}"
    )
    add(
        "MULTIPLICITY_BUCKETS "
        + " ".join(
            f"{bk_name}=({screened['mult'][bk_name]['n_windows']}w,{screened['mult'][bk_name]['n_rows']}r)"
            for bk_name in ("k1", "k2", "k3", "k4plus")
        )
    )
    add(
        f"ISSUED_LINES v4_issued={bk['v4_issued']} v4_labelled={bk['v4_labelled']} "
        f"v4_backed={bk['v4_backed']} v4_unadj={bk['v4_unadj']} "
        f"v3_issued={bk['v3_issued']} v3_labelled={bk['v3_labelled']} "
        f"v3_backed={bk['v3_backed']} v3_unadj={bk['v3_unadj']}"
    )

    add("")
    add("[BASELINE_REPRODUCTION_5251]")
    add(
        f"OLD_MANY_HITS v4={om['v4_0']}/{om['n']} ({fmt_pct(om['v4_0'], om['n'])}%) "
        f"v3={om['v3_0']}/{om['n']} ({fmt_pct(om['v3_0'], om['n'])}%) "
        f"gain={fmt_signed(om['gain_pp'])}pp date_ci={fmt_ci(screened['boot']['date']['gain'][('all', 'old_many')])}"
    )
    add(f"OLD_MANY_VENN both={om['both']} v4_only={om['v4_only']} v3_only={om['v3_only']} neither={om['neither']}")
    add(
        f"BACKING_RATE v4={bk['v4_backed']}/{bk['v4_labelled']} ({fmt_pct(bk['v4_backed'], bk['v4_labelled'])}%) "
        f"v3={bk['v3_backed']}/{bk['v3_labelled']} ({fmt_pct(bk['v3_backed'], bk['v3_labelled'])}%) "
        f"delta={fmt_signed(bk['delta_pp'])}pp "
        f"date_ci={fmt_ci(screened['boot']['date']['backing'])} "
        f"rec_ci={fmt_ci(screened['boot']['rec']['backing'])}"
    )
    add(
        f"DOMINANT_DATE_REFIT_5251 date={dom_date} rows={nd_om['n']} "
        f"v4={nd_om['v4_0']}/{nd_om['n']} v3={nd_om['v3_0']}/{nd_om['n']} "
        f"gain={fmt_signed(nd_om['gain_pp'])}pp "
        f"back_v4={nd_bk['v4_backed']}/{nd_bk['v4_labelled']} "
        f"back_v3={nd_bk['v3_backed']}/{nd_bk['v3_labelled']} "
        f"back_delta={fmt_signed(nd_bk['delta_pp'])}pp"
    )
    add(f"BASELINE_REPRODUCTION_GATE={'PASS' if baseline_pass else 'FAIL'}")

    add("")
    add("[PRIMARY_2X2_SCREENED]")
    for cell in CELLS:
        c = screened["all"]["cells"][cell]
        d_pair = screened["boot"]["date"]["gain"][("all", cell)]
        r_pair = screened["boot"]["rec"]["gain"][("all", cell)]
        w_pair = screened["boot"]["win"]["gain"][("all", cell)]
        dw = ci_width(d_pair)
        rw = ci_width(r_pair)
        ww = ci_width(w_pair)
        r_ratio = f"{rw / dw:.3f}" if (dw and rw is not None) else "NA"
        w_ratio = f"{ww / dw:.3f}" if (dw and ww is not None) else "NA"
        add(
            f"CELL {cell} v4={c['v4_0']}/{c['n']} ({fmt_pct(c['v4_0'], c['n'])}%) "
            f"v3={c['v3_0']}/{c['n']} ({fmt_pct(c['v3_0'], c['n'])}%) "
            f"gain={fmt_signed(c['gain_pp'])}pp "
            f"date_ci={fmt_ci(d_pair)} rec_ci={fmt_ci(r_pair)} win_naive_ci={fmt_ci(w_pair)} "
            f"width_ratio_rec_vs_date={r_ratio} width_ratio_win_vs_date={w_ratio}"
        )
        add(
            f"CELL_VENN {cell} both={c['both']} v4_only={c['v4_only']} "
            f"v3_only={c['v3_only']} neither={c['neither']}"
        )

    add("")
    add("[FACTOR_DECOMPOSITION]")
    decomp_specs = (
        ("geom_under_many", "right_many", "old_many"),
        ("geom_under_1to1", "right_1to1", "old_1to1"),
        ("assign_under_old", "old_1to1", "old_many"),
        ("assign_under_right", "right_1to1", "right_many"),
        ("combined", "right_1to1", "old_many"),
    )
    for dk, c_hi, c_lo in decomp_specs:
        hi = screened["all"]["cells"][c_hi]
        lo = screened["all"]["cells"][c_lo]
        dv4 = hi["v4_0"] - lo["v4_0"]
        dv3 = hi["v3_0"] - lo["v3_0"]
        dg = hi["gain_pp"] - lo["gain_pp"]
        add(
            f"DECOMP {dk} ({c_hi}-{c_lo}) dv4_rows={dv4:+d} dv3_rows={dv3:+d} "
            f"dgain={dg:+.3f}pp date_ci={fmt_ci(screened['boot']['date']['decomp'][dk])}"
        )

    add("")
    add("[AMBIGUITY_AND_ASSIGNMENT]")
    for stratum_name, amb_dict in (
        ("all", screened["amb_all"]),
        ("single", screened["amb_single"]),
        ("multi", screened["amb_multi"]),
    ):
        for geom in ("old", "right"):
            for finder, flabel in (("new", "v4"), ("old", "v3")):
                a = amb_dict[(geom, finder)]
                add(
                    f"AMBIG stratum={stratum_name} geom={geom} finder={flabel} "
                    f"windows={a['windows']} hit_windows={a['hit_windows']} "
                    f"loss_windows={a['loss_windows']} loss_rows={a['loss_rows']} "
                    f"shared_line_windows={a['shared_line_windows']} "
                    f"ambig_matching_windows={a['ambiguous_matching_windows']} "
                    f"ambig_target_set_windows={a['ambiguous_target_set_windows']} "
                    f"min_res_tied_windows={a['min_res_tied_windows']} "
                    f"rows_forced_hit={a['forced_hit']} rows_ambig_target={a['ambiguous_target']} "
                    f"rows_forced_miss={a['forced_miss']}"
                )

    add("")
    add("[STRATA_MULTIPLICITY]")
    for sname in ("single", "multi"):
        for cell in CELLS:
            c = screened[sname]["cells"][cell]
            add(
                f"STRATUM {sname} {cell} windows={screened[sname]['n_windows']} "
                f"v4={c['v4_0']}/{c['n']} ({fmt_pct(c['v4_0'], c['n'])}%) "
                f"v3={c['v3_0']}/{c['n']} ({fmt_pct(c['v3_0'], c['n'])}%) "
                f"gain={fmt_signed(c['gain_pp'])}pp "
                f"date_ci={fmt_ci(screened['boot']['date']['gain'][(sname, cell)])} "
                f"rec_ci={fmt_ci(screened['boot']['rec']['gain'][(sname, cell)])} "
                f"win_naive_ci={fmt_ci(screened['boot']['win']['gain'][(sname, cell)])}"
            )
    for bname in ("k1", "k2", "k3", "k4plus"):
        b = screened["mult"][bname]
        for cell in CELLS:
            c = b["cells"][cell]
            add(
                f"MULT {bname} {cell} windows={b['n_windows']} "
                f"v4={c['v4_0']}/{c['n']} ({fmt_pct(c['v4_0'], c['n'])}%) "
                f"v3={c['v3_0']}/{c['n']} ({fmt_pct(c['v3_0'], c['n'])}%) "
                f"gain={fmt_signed(c['gain_pp'])}pp"
            )

    add("")
    add("[SHIFT_CONTROLS_40MS]")
    for sname in ("all", "single", "multi"):
        for cell in CELLS:
            c = screened[sname]["cells"][cell]
            add(
                f"SHIFT {sname} {cell} n={c['n']} "
                f"up40_v4={c['v4_up']} up40_v3={c['v3_up']} up40_diff={fmt_signed(c['up_diff_pp'])}pp "
                f"dn40_v4={c['v4_dn']} dn40_v3={c['v3_dn']} dn40_diff={fmt_signed(c['dn_diff_pp'])}pp "
                f"net_up={fmt_signed(c['net_up_pp'])}pp "
                f"net_up_date_ci={fmt_ci(screened['boot']['date']['net_up'][(sname, cell)])} "
                f"net_up_rec_ci={fmt_ci(screened['boot']['rec']['net_up'][(sname, cell)])} "
                f"net_sym={fmt_signed(c['net_sym_pp'])}pp "
                f"net_sym_date_ci={fmt_ci(screened['boot']['date']['net_sym'][(sname, cell)])}"
            )

    add("")
    add("[DOMINANT_DATE_REMOVED_REFIT]")
    add(
        f"NO_DOM_COHORT removed_date={dom_date} removed_rows={screened['dominant_date_rows']} "
        f"dates={no_dom['n_dates']} dates_with_minutes={no_dom['n_dates_with_minutes']} "
        f"active_recordings={no_dom['n_active_recs']} abstentions={no_dom['abstentions']} "
        f"windows={no_dom['all']['n_windows']} single_w={no_dom['single']['n_windows']} "
        f"multi_w={no_dom['multi']['n_windows']} rows={no_dom['all']['n_rows']}"
    )
    add(
        f"NO_DOM_BACKING v4={nd_bk['v4_backed']}/{nd_bk['v4_labelled']} "
        f"v3={nd_bk['v3_backed']}/{nd_bk['v3_labelled']} "
        f"delta={fmt_signed(nd_bk['delta_pp'])}pp "
        f"date_ci={fmt_ci(no_dom['boot']['date']['backing'])} "
        f"rec_ci={fmt_ci(no_dom['boot']['rec']['backing'])}"
    )
    for sname in ("all", "single", "multi"):
        for cell in CELLS:
            c = no_dom[sname]["cells"][cell]
            add(
                f"NO_DOM {sname} {cell} v4={c['v4_0']}/{c['n']} ({fmt_pct(c['v4_0'], c['n'])}%) "
                f"v3={c['v3_0']}/{c['n']} ({fmt_pct(c['v3_0'], c['n'])}%) "
                f"gain={fmt_signed(c['gain_pp'])}pp "
                f"date_ci={fmt_ci(no_dom['boot']['date']['gain'][(sname, cell)])} "
                f"rec_ci={fmt_ci(no_dom['boot']['rec']['gain'][(sname, cell)])} "
                f"win_naive_ci={fmt_ci(no_dom['boot']['win']['gain'][(sname, cell)])} "
                f"up40_v4={c['v4_up']} up40_v3={c['v3_up']} "
                f"dn40_v4={c['v4_dn']} dn40_v3={c['v3_dn']} "
                f"net_up={fmt_signed(c['net_up_pp'])}pp "
                f"net_up_date_ci={fmt_ci(no_dom['boot']['date']['net_up'][(sname, cell)])}"
            )
    for geom in ("old", "right"):
        for finder, flabel in (("new", "v4"), ("old", "v3")):
            a = no_dom["amb_all"][(geom, finder)]
            add(
                f"NO_DOM_AMBIG geom={geom} finder={flabel} "
                f"loss_windows={a['loss_windows']} loss_rows={a['loss_rows']} "
                f"ambig_matching_windows={a['ambiguous_matching_windows']} "
                f"ambig_target_set_windows={a['ambiguous_target_set_windows']}"
            )

    add("")
    add("[OVERLAP_AND_PARITY_SUBGRIDS]")
    for geom in ("old", "right"):
        for mode in ("many", "1to1"):
            for finder, flabel in (("new", "v4"), ("old", "v3")):
                n_hit, n_multi, pct = screened["reuse"][(geom, mode, finder)]
                add(
                    f"CROSS_WINDOW_REUSE geom={geom} mode={mode} finder={flabel} "
                    f"lines_hitting_ge1_win={n_hit} lines_hitting_ge2_win={n_multi} share={pct:.3f}%"
                )
    add(f"PARITY_SUBGRID_MAX_CROSS_WINDOW_REUSE={screened['parity_reuse_max']}")
    for par in ("odd", "even"):
        for cell in CELLS:
            c = screened[par]["cells"][cell]
            add(
                f"PARITY {par} {cell} windows={screened[par]['n_windows']} "
                f"v4={c['v4_0']}/{c['n']} ({fmt_pct(c['v4_0'], c['n'])}%) "
                f"v3={c['v3_0']}/{c['n']} ({fmt_pct(c['v3_0'], c['n'])}%) "
                f"gain={fmt_signed(c['gain_pp'])}pp "
                f"date_ci={fmt_ci(screened['boot']['date']['gain'][(par, cell)])} "
                f"rec_ci={fmt_ci(screened['boot']['rec']['gain'][(par, cell)])}"
            )

    add("")
    add("[SECONDARY_CONTEXT]")
    ubk = unscreened["backing"]
    add(
        f"UNSCREENED_COHORT dates={unscreened['n_dates']} dates_with_minutes={unscreened['n_dates_with_minutes']} "
        f"active_recordings={unscreened['n_active_recs']} abstentions={unscreened['abstentions']} "
        f"rows={unscreened['all']['n_rows']} "
        f"back_v4={ubk['v4_backed']}/{ubk['v4_labelled']} back_v3={ubk['v3_backed']}/{ubk['v3_labelled']} "
        f"back_delta={fmt_signed(ubk['delta_pp'])}pp date_ci={fmt_ci(unscreened['boot']['date']['backing'])}"
    )
    for cell in CELLS:
        c = unscreened["all"]["cells"][cell]
        add(
            f"UNSCREENED {cell} v4={c['v4_0']}/{c['n']} ({fmt_pct(c['v4_0'], c['n'])}%) "
            f"v3={c['v3_0']}/{c['n']} ({fmt_pct(c['v3_0'], c['n'])}%) "
            f"gain={fmt_signed(c['gain_pp'])}pp "
            f"date_ci={fmt_ci(unscreened['boot']['date']['gain'][('all', cell)])}"
        )
    pbk = pooled["backing"]
    add(
        f"POOLED_COHORT rows={pooled['all']['n_rows']} abstentions={pooled['abstentions']} "
        f"back_v4={pbk['v4_backed']}/{pbk['v4_labelled']} back_v3={pbk['v3_backed']}/{pbk['v3_labelled']} "
        f"back_delta={fmt_signed(pbk['delta_pp'])}pp"
    )
    for cell in CELLS:
        c = pooled["all"]["cells"][cell]
        add(
            f"POOLED {cell} v4={c['v4_0']}/{c['n']} ({fmt_pct(c['v4_0'], c['n'])}%) "
            f"v3={c['v3_0']}/{c['n']} ({fmt_pct(c['v3_0'], c['n'])}%) "
            f"gain={fmt_signed(c['gain_pp'])}pp"
        )
    for dep in sorted(VOTE_DEPLOYMENTS):
        ds = screened["dep"][dep]
        c_om = ds["agg"]["cells"]["old_many"]
        c_r1 = ds["agg"]["cells"]["right_1to1"]
        l4 = ds["amb"][("right", "new")]["loss_rows"]
        l3 = ds["amb"][("right", "old")]["loss_rows"]
        add(
            f"DEPLOYMENT {dep} windows={ds['agg']['n_windows']} multi_w={ds['multi_windows']} "
            f"rows={c_om['n']} "
            f"old_many_v4={c_om['v4_0']} old_many_v3={c_om['v3_0']} old_many_gain={fmt_signed(c_om['gain_pp'])}pp "
            f"right_1to1_v4={c_r1['v4_0']} right_1to1_v3={c_r1['v3_0']} right_1to1_gain={fmt_signed(c_r1['gain_pp'])}pp "
            f"right_1to1_loss_v4={l4} right_1to1_loss_v3={l3}"
        )

    add("")
    add("[VERDICTS]")
    add(f"GATE_ADEQUACY={'PASS' if adequacy_ok else 'FAIL'}")
    add(f"GATE_RIGHT_1TO1_RAW_DATE_CI_GT_0={'PASS' if gate_raw_date else 'FAIL'}")
    add(f"GATE_RIGHT_1TO1_NET_UP40_DATE_CI_GT_0={'PASS' if gate_net_date else 'FAIL'}")
    add(f"GATE_RIGHT_1TO1_RAW_REC_CI_GT_0={'PASS' if gate_raw_rec else 'FAIL'}")
    add(f"GATE_RIGHT_1TO1_NO_DOMINANT_REFIT_GT_0={'PASS' if gate_no_dom else 'FAIL'}")
    add(f"GATE_BACKING_DATE_CI_GT_MINUS3={'PASS' if gate_back_date else 'FAIL'}")
    add(f"GATE_BACKING_NO_DOMINANT_GT_MINUS3={'PASS' if gate_back_no_dom else 'FAIL'}")
    add(f"MATCH_VERDICT={match_verdict}")
    add(f"JOINT_VERDICT={joint_verdict}")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Atlantic echo geometry and 1-to-1 assignment audit.")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic unit tests only.")
    parser.add_argument(
        "--no-write",
        action="store_true",
        help="Verify generated summary matches existing summary.txt byte-for-byte without writing.",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(os.environ["WHALES_DATA_DIR"]) if os.environ.get("WHALES_DATA_DIR") else None,
        help="Optional local directory mirroring repository relative input paths (defaults to $WHALES_DATA_DIR or Git blobs).",
    )
    args = parser.parse_args()

    if args.self_test:
        run_self_tests()
        print("SELF_TEST PASS")
        return 0

    text = build_summary(args.data_dir)
    if args.no_write:
        if not SUMMARY_PATH.exists():
            print("ERROR: summary.txt does not exist", file=sys.stderr)
            return 1
        existing = SUMMARY_PATH.read_bytes()
        if existing != text.encode("utf-8"):
            print("ERROR: --no-write output differs from summary.txt", file=sys.stderr)
            for idx, (a, b) in enumerate(
                zip(existing.decode("utf-8", errors="replace").splitlines(), text.splitlines()), 1
            ):
                if a != b:
                    print(f"First diff at line {idx}:\n  file: {a}\n  calc: {b}", file=sys.stderr)
                    break
            return 1
        print(f"NO_WRITE_CHECK PASS: 0 differences across {len(text.splitlines())} lines of summary.txt")
        return 0

    SUMMARY_PATH.write_bytes(text.encode("utf-8"))
    print(f"Wrote {SUMMARY_PATH.relative_to(ROOT)} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
