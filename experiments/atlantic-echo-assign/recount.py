#!/usr/bin/env python3
"""Independent verification program for experiments/atlantic-echo-assign/summary.txt.

Independent implementation with zero imports from analyze.py. First verifies the
frozen plan.md SHA-256 and all 13 pinned input SHA-256 digests before parsing any
CSV row, runs its own independent synthetic self-tests, enforces the #5447 echo
integrity and exact #5251 baseline reproduction gates fail-closed before scoring
new cells, and independently recomputes 100% of every section and line in summary.txt
using distinct algorithms:
- CSV parsing: gzip.decompress + csv.reader with positional column indices.
- UTC midnight grouping: Disjoint-Set Union (Union-Find).
- Out-of-fold v4 cutoff: ascending distinct-score scan using fractions.Fraction.
- Maximum bipartite matching: Kuhn's DFS augmenting path algorithm, certified on
  every single window by Konig's minimum vertex cover theorem (|M| == |MVC|).
- Unweighted matching ambiguity & target classification: Dulmage-Mendelsohn
  alternating-graph BFS from unmatched targets + unmatched-line degree check +
  Tarjan's SCC cycle detection on the contracted matched-pair graph.
- Secondary min-residual matching & tie audit: O(N^3) Hungarian algorithm on a
  padded square cost matrix, with exact Murty disjoint-subspace partitioning
  to enumerate all optimal-residual matchings for canonical tie resolution.
- Bootstrap: direct draw-by-draw cluster accumulation with random.Random(4607).

Checks 100% of all lines in summary.txt with 0 skips and 0 mismatches.

Usage:
    python3 -I -B experiments/atlantic-echo-assign/recount.py --self-test
    python3 -I -B experiments/atlantic-echo-assign/recount.py
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import heapq
import math
import os
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict, deque
from datetime import datetime, timedelta
from fractions import Fraction
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
REPO = FOLDER.parents[1]
PLAN_FILE = FOLDER / "plan.md"
SUMMARY_FILE = FOLDER / "summary.txt"

EXPECTED_PLAN_SHA = "e8fe8491c4d34bbae4fcc860974b8ce08a5840ea4d56da846528fc802560417a"

COMMIT_T4607 = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
COMMIT_PROP = "dfb6265327f568eb399cbf8bfa17026538b8e67e"
COMMIT_ECHO = "feb91e420427298c3be07da54c60c8229f620afa"

STATIONS = (
    "BLE2018-384",
    "BLE2019-705",
    "SAV2018-509",
    "WIL2018-504",
    "HAT2018-501",
    "HAT2019-378",
    "VAC2018-510",
    "VAC2019-510",
)

MISSED_PROP_KEYS = (
    "VAC2019-510_20200308T180101Z",
    "VAC2019-510_20200308T182101Z",
)

INPUT_MANIFEST = (
    (COMMIT_T4607, "experiments/echo-version-4/new/atlantic-recordings.csv.gz",
     "87e3da75d98a6120822bfc7261c9c2a835ed2cfae36d30e6de1efd90286d59c7"),
    (COMMIT_T4607, "experiments/echo-version-4/new/atlantic-lines.csv.gz",
     "aa39845b2d9bb64c69499dbe6371f8cc0390a332ff7be3811f33c1dab6e0946e"),
    (COMMIT_T4607, "experiments/echo-version-4/new/atlantic-minutes.csv.gz",
     "a8be314235e68e11cd5f34cf0e61b6a01df3ae06868d4f4d7ed9f37ee0315677"),
    (COMMIT_PROP, "experiments/whale-minutes/beats.csv.gz",
     "8a762ec685005ed0146476366aed58b6a46c82ca8ecd444de815834919d24421"),
    (COMMIT_PROP, "experiments/whale-minutes/whales/BLE2018-384.csv.gz",
     "f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4"),
    (COMMIT_PROP, "experiments/whale-minutes/whales/BLE2019-705.csv.gz",
     "db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e"),
    (COMMIT_PROP, "experiments/whale-minutes/whales/SAV2018-509.csv.gz",
     "b6d4bee424e63963bf634969441f0b8d214932bab09ec1f2b853aa3cb6149144"),
    (COMMIT_PROP, "experiments/whale-minutes/whales/WIL2018-504.csv.gz",
     "2fd3e6686ee714caf626612f03eb74e6cd36145f9bf3ba56c386a9d6fd89e08e"),
    (COMMIT_PROP, "experiments/whale-minutes/whales/HAT2018-501.csv.gz",
     "aede0fa88516a820216e7320afe9b4da544963369005088c8a5f470f5e501df2"),
    (COMMIT_PROP, "experiments/whale-minutes/whales/HAT2019-378.csv.gz",
     "34d1083141bbbffe3aaec9f6c2d71eaf6b3d31c0831727046dc20b77c20ca26e"),
    (COMMIT_PROP, "experiments/whale-minutes/whales/VAC2018-510.csv.gz",
     "ac5cba2e7f6eb325f0e575dac3292d7610b33b7f6fa24ccbc338931c74e87265"),
    (COMMIT_PROP, "experiments/whale-minutes/whales/VAC2019-510.csv.gz",
     "cd95f24a0752de8038da8c0f8510142795dbfb87f378fc33aa6e4365a87ab0b0"),
    (COMMIT_ECHO, "experiments/found-again/version4.csv.gz",
     "34b518d331c0ade3dbd758f18ce9f0645bdc48043bb11d1172af3ba2fa270fd0"),
)

BOOT_SEED = 4607
BOOT_N = 10000
CELL_NAMES = ("old_many", "old_1to1", "right_many", "right_1to1")
TIE_EPS = 1e-9


def fetch_verified_bytes(commit: str, rel_path: str, digest: str, data_dir: Path | None) -> bytes:
    raw: bytes | None = None
    origin = f"git:{commit}:{rel_path}"
    if data_dir is not None:
        p = data_dir / rel_path
        if p.is_file():
            raw = p.read_bytes()
            origin = str(p)
    if raw is None:
        raw = subprocess.check_output(["git", "show", f"{commit}:{rel_path}"], cwd=REPO)
    got = hashlib.sha256(raw).hexdigest()
    if got != digest:
        raise SystemExit(f"SHA-256 mismatch for {origin}: expected {digest}, got {got}")
    return raw


def decode_gz_csv(raw: bytes) -> tuple[dict[str, int], list[list[str]]]:
    text = gzip.decompress(raw).decode("utf-8")
    rows = list(csv.reader(text.splitlines()))
    header = {col: idx for idx, col in enumerate(rows[0])}
    return header, rows[1:]


def to_finite(s: str) -> float:
    val = float(s)
    if not math.isfinite(val):
        raise ValueError(f"Non-finite value: {s!r}")
    return val


def sample_median(xs: list[float]) -> float:
    s = sorted(xs)
    k = len(s)
    if k == 0:
        raise ValueError("Empty sample for median")
    h = k // 2
    return s[h] if (k & 1) else 0.5 * (s[h - 1] + s[h])


# ---------------------------------------------------------------------------
# Disjoint-Set Union (Union-Find) for UTC midnight date grouping
# ---------------------------------------------------------------------------

class UnionFind:
    def __init__(self) -> None:
        self.parent: dict[str, str] = {}

    def add(self, x: str) -> None:
        if x not in self.parent:
            self.parent[x] = x

    def find(self, x: str) -> str:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        # Always root at the lexicographically earliest YYYYMMDD date
        if ra < rb:
            self.parent[rb] = ra
        else:
            self.parent[ra] = rb


# ---------------------------------------------------------------------------
# Exact Fraction Ascending Cutoff Selection
# ---------------------------------------------------------------------------

def cutoff_fraction_scan(old_flags: list[int], new_scored: list[tuple[float, int]]) -> float | None:
    if len(old_flags) < 20:
        return None
    target_rate = Fraction(sum(old_flags), len(old_flags))
    distinct_scores = sorted({sc for sc, _ in new_scored})
    for cand in distinct_scores:
        surv = [b for sc, b in new_scored if sc >= cand]
        if len(surv) >= 20 and Fraction(sum(surv), len(surv)) >= target_rate:
            return cand
    return None


# ---------------------------------------------------------------------------
# Independent Bipartite Algorithms:
#   1. Kuhn's DFS + Konig Minimum Vertex Cover Optimality Proof
#   2. Dulmage-Mendelsohn Alternating BFS + Tarjan SCC Cycle Detection
#   3. O(N^3) Hungarian Algorithm + Branch-and-Bound Canonical Tie Resolution
# ---------------------------------------------------------------------------

def kuhn_with_konig_certificate(
    n_l: int,
    n_r: int,
    adj: list[list[int]],
) -> tuple[int, list[int], list[int]]:
    """Find maximum bipartite matching via Kuhn's DFS and certify optimality via Konig's theorem."""
    match_l = [-1] * n_l
    match_r = [-1] * n_r

    def try_augment(u: int, seen_r: list[bool]) -> bool:
        for v in adj[u]:
            if seen_r[v]:
                continue
            seen_r[v] = True
            if match_r[v] == -1 or try_augment(match_r[v], seen_r):
                match_r[v] = u
                match_l[u] = v
                return True
        return False

    card = 0
    for u in range(n_l):
        seen_r = [False] * n_r
        if try_augment(u, seen_r):
            card += 1

    # Formal Konig Minimum Vertex Cover certificate:
    # 1. Verify M is a valid matching
    edge_sets = [set(nb) for nb in adj]
    m_edges = 0
    for u in range(n_l):
        v = match_l[u]
        if v != -1:
            if match_r[v] != u or v not in edge_sets[u]:
                raise AssertionError("Kuhn matching validity failed")
            m_edges += 1
    if m_edges != card:
        raise AssertionError("Kuhn cardinality count mismatch")

    # 2. Construct alternating-tree reachable sets Z_L, Z_R from unmatched left vertices
    vis_l = [False] * n_l
    vis_r = [False] * n_r
    q: deque[int] = deque()
    for u in range(n_l):
        if match_l[u] == -1:
            vis_l[u] = True
            q.append(u)
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v != match_l[u] and not vis_r[v]:
                vis_r[v] = True
                u2 = match_r[v]
                if u2 != -1 and not vis_l[u2]:
                    vis_l[u2] = True
                    q.append(u2)

    cover_l = {u for u in range(n_l) if not vis_l[u]}
    cover_r = {v for v in range(n_r) if vis_r[v]}

    # 3. Verify every edge is covered and |cover| == |M| (proves M is maximum!)
    for u in range(n_l):
        for v in adj[u]:
            if u not in cover_l and v not in cover_r:
                raise AssertionError(f"Konig cover misses edge ({u}, {v})")
    if len(cover_l) + len(cover_r) != card:
        raise AssertionError(f"Konig duality failed: |C|={len(cover_l) + len(cover_r)} != |M|={card}")

    return card, match_l, match_r


def has_cycle_tarjan_scc(n_nodes: int, dir_adj: list[list[int]]) -> bool:
    """Return True iff the directed graph (without self-loops) has a strongly connected component of size >= 2."""
    index_counter = 0
    indices = [-1] * n_nodes
    lowlink = [0] * n_nodes
    on_stack = [False] * n_nodes
    stack: list[int] = []
    found_cycle = False

    def strongconnect(v: int) -> None:
        nonlocal index_counter, found_cycle
        indices[v] = index_counter
        lowlink[v] = index_counter
        index_counter += 1
        stack.append(v)
        on_stack[v] = True
        for w in dir_adj[v]:
            if indices[w] == -1:
                strongconnect(w)
                if lowlink[w] < lowlink[v]:
                    lowlink[v] = lowlink[w]
            elif on_stack[w]:
                if indices[w] < lowlink[v]:
                    lowlink[v] = indices[w]
        if lowlink[v] == indices[v]:
            comp_size = 0
            while True:
                w = stack.pop()
                on_stack[w] = False
                comp_size += 1
                if w == v:
                    break
            if comp_size >= 2:
                found_cycle = True

    for v in range(n_nodes):
        if indices[v] == -1:
            strongconnect(v)
            if found_cycle:
                return True
    return False


def dulmage_mendelsohn_ambiguity(
    n_l: int,
    n_r: int,
    adj: list[list[int]],
    card: int,
    match_l: list[int],
    match_r: list[int],
) -> tuple[bool, bool, int, int, int]:
    """Classify matching uniqueness, target-subset ambiguity, and forced/ambiguous/miss targets
    via Dulmage-Mendelsohn alternating-graph BFS + Tarjan SCC (zero deletion re-matching).
    """
    if card == 0:
        return False, False, 0, 0, n_r

    rev_adj: list[list[int]] = [[] for _ in range(n_r)]
    for u in range(n_l):
        for v in adj[u]:
            rev_adj[v].append(u)

    # A. Alternating BFS from unmatched right vertices U_free:
    #    v (in U_free or reached U(M)) --(non-M)--> u in V(M) --(M)--> match_l[u] in U(M).
    evictable_r = [False] * n_r
    q: deque[int] = deque()
    for v in range(n_r):
        if match_r[v] == -1:
            q.append(v)
    vis_r_bfs = [match_r[v] == -1 for v in range(n_r)]
    while q:
        v = q.popleft()
        for u in rev_adj[v]:
            if match_l[u] == v:
                continue
            v2 = match_l[u]
            if v2 == -1:
                raise AssertionError("Augmenting path exists in supposedly maximum matching")
            if not vis_r_bfs[v2]:
                vis_r_bfs[v2] = True
                evictable_r[v2] = True
                q.append(v2)

    forced_hit = 0
    ambig_target = 0
    forced_miss = 0
    for v in range(n_r):
        if match_r[v] != -1:
            if evictable_r[v]:
                ambig_target += 1
            else:
                forced_hit += 1
        else:
            if rev_adj[v]:
                ambig_target += 1
            else:
                forced_miss += 1

    ambig_target_set = any(evictable_r)

    # B. Unmatched left vertex with any incident edge -> even alternating path flip exists
    has_free_left_alt = any(match_l[u] == -1 and len(adj[u]) > 0 for u in range(n_l))

    # C. Alternating cycle inside V(M) union U(M) -> Tarjan SCC of size >= 2 on matched pairs
    matched_pairs = [(u, match_l[u]) for u in range(n_l) if match_l[u] != -1]
    r_to_pair_idx = {v: idx for idx, (_, v) in enumerate(matched_pairs)}
    contracted: list[list[int]] = [[] for _ in range(card)]
    for idx, (u, v_self) in enumerate(matched_pairs):
        for v_nb in adj[u]:
            if v_nb != v_self and v_nb in r_to_pair_idx:
                contracted[idx].append(r_to_pair_idx[v_nb])
    has_alt_cycle = has_cycle_tarjan_scc(card, contracted)

    ambig_matching = ambig_target_set or has_free_left_alt or has_alt_cycle
    return ambig_matching, ambig_target_set, forced_hit, ambig_target, forced_miss


def hungarian_solve(cost_mat: list[list[float]]) -> list[int]:
    """O(N^3) potential-based Hungarian algorithm minimizing sum_i cost_mat[i][p[i]].
    Returns row_to_col[0..N-1] (0-indexed).
    """
    n = len(cost_mat)
    if n == 0:
        return []
    u = [0.0] * (n + 1)
    v = [0.0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [math.inf] * (n + 1)
        used = [False] * (n + 1)
        row_i = cost_mat[i - 1]
        while True:
            used[j0] = True
            i0 = p[j0]
            row_cur = cost_mat[i0 - 1]
            delta = math.inf
            j1 = 0
            u_i0 = u[i0]
            for j in range(1, n + 1):
                if not used[j]:
                    cur = row_cur[j - 1] - u_i0 - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    row_to_col = [-1] * n
    for j in range(1, n + 1):
        row_to_col[p[j] - 1] = j - 1
    return row_to_col


def hungarian_min_residual(
    n_l: int,
    n_r: int,
    edge_res: dict[tuple[int, int], float],
    left_meta: list[tuple[int, float]],
    right_meta: list[int],
    expected_card: int,
) -> tuple[bool, list[tuple[int, int]]]:
    """Solve max-cardinality min-residual matching using the Hungarian algorithm,
    check for residual ties within 1e-9 ms, and resolve any ties canonically.
    """
    if expected_card == 0:
        return False, []
    dim = max(n_l, n_r)
    big = 100.0 * (min(n_l, n_r) + 1)

    def run_h(
        forbid_edges: frozenset[tuple[int, int]] = frozenset(),
        forbid_l: frozenset[int] = frozenset(),
        forbid_r: frozenset[int] = frozenset(),
    ):
        mat = [[big] * dim for _ in range(dim)]
        for (i, j), r in edge_res.items():
            if (i, j) in forbid_edges or i in forbid_l or j in forbid_r:
                continue
            mat[i][j] = r
        assign = hungarian_solve(mat)
        pairs = []
        for i in range(n_l):
            j = assign[i]
            if j < n_r and (i, j) in edge_res:
                if (i, j) in forbid_edges or i in forbid_l or j in forbid_r:
                    continue
                pairs.append((i, j))
        tot_r = math.fsum(edge_res[e] for e in pairs)
        return len(pairs), tot_r, pairs

    c0, best_res, pairs0 = run_h()
    if c0 != expected_card:
        raise AssertionError(f"Hungarian cardinality mismatch: {c0} != {expected_card}")

    tied = False
    for e in pairs0:
        c_alt, res_alt, _ = run_h(forbid_edges=frozenset((e,)))
        if c_alt == expected_card and (res_alt - best_res) <= TIE_EPS:
            tied = True
            break
    if not tied:
        return False, sorted(pairs0, key=lambda pr: (right_meta[pr[1]], left_meta[pr[0]][0]))

    # Exact secondary tie resolution via Murty's disjoint subspace partitioning algorithm
    # backed by Hungarian: conservative +1e-12 is used ONLY for heap/branch exploration,
    # while final acceptance and score tie checks use math.fsum and strict <= 1e-9.
    budget = best_res + TIE_EPS
    seq = 0
    heap: list = []
    heapq.heappush(heap, (best_res, seq, sorted(pairs0), frozenset(), frozenset(), frozenset(), frozenset()))
    all_opt: list[list[tuple[int, int]]] = []

    while heap and heap[0][0] <= budget + 1e-12:
        cur_res, _s, cur_pairs, forced, forbidden, used_l, used_r = heapq.heappop(heap)
        if len(cur_pairs) != expected_card:
            raise AssertionError("Murty popped non-maximum matching")
        exact_full_res = math.fsum(edge_res[e] for e in cur_pairs)
        if (exact_full_res - best_res) <= TIE_EPS:
            all_opt.append(cur_pairs)

        free_edges = [e for e in cur_pairs if e not in forced]
        for k, e_ban in enumerate(free_edges):
            prefix = free_edges[:k]
            new_forced = forced | frozenset(prefix)
            new_ul = used_l | frozenset(u for u, _ in prefix)
            new_ur = used_r | frozenset(v for _, v in prefix)
            new_forbidden = forbidden | frozenset((e_ban,))
            rem_need = expected_card - len(new_forced)
            if rem_need == 0:
                continue
            c_rem, _r_rem, rem_pairs = run_h(
                forbid_edges=new_forbidden, forbid_l=new_ul, forbid_r=new_ur
            )
            if c_rem == rem_need:
                full_pairs = sorted(list(new_forced) + rem_pairs)
                full_res = math.fsum(edge_res[e] for e in full_pairs)
                if full_res <= budget + 1e-12:
                    seq += 1
                    heapq.heappush(
                        heap,
                        (full_res, seq, full_pairs, new_forced, new_forbidden, new_ul, new_ur),
                    )

    if len(all_opt) < 2:
        raise AssertionError("Murty failed to enumerate tied optimal-residual matchings")

    scored_opt = [(math.fsum(left_meta[i][1] for i, _ in m), m) for m in all_opt]
    max_score = max(sc for sc, _ in scored_opt)
    top_scored = [m for sc, m in scored_opt if (max_score - sc) <= TIE_EPS]
    chosen = min(top_scored, key=lambda m: tuple(sorted((right_meta[j], left_meta[i][0]) for i, j in m)))
    if (math.fsum(edge_res[e] for e in chosen) - best_res) > TIE_EPS:
        raise AssertionError("Murty canonical matching violated full-matching residual budget")
    if (max_score - math.fsum(left_meta[i][1] for i, _ in chosen)) > TIE_EPS:
        raise AssertionError("Murty canonical matching violated full-matching score tolerance")
    return True, sorted(chosen, key=lambda pr: (right_meta[pr[1]], left_meta[pr[0]][0]))


def evaluate_window(
    cand_lines: list[tuple[int, float, float, float, float]],
    targets: list[tuple[int, str, float, float, list[tuple[float, float]]]],
    geom: str,
    shift_ms: float,
    compute_canonical: bool,
) -> dict:
    n_l = len(cand_lines)
    n_r = len(targets)
    adj: list[list[int]] = [[] for _ in range(n_l)]
    edge_res: dict[tuple[int, int], float] = {}
    deg_r = [0] * n_r
    deg_l = [0] * n_l

    for i, (lid, mid_l, ms_l, way_l, _sc) in enumerate(cand_lines):
        for j, (mid_id, _wh, mid_t, ms_t, echoes_t) in enumerate(targets):
            if abs(mid_t - mid_l) > 20.0:
                continue
            if geom == "old":
                res = abs(ms_l + way_l * (mid_t - mid_l) - 1.0 - (ms_t + shift_ms))
            else:
                res = sample_median([abs((ms_l + way_l * (t - mid_l)) - 1.0 - (g + shift_ms)) for t, g in echoes_t])
            if res < 4.0:
                adj[i].append(j)
                edge_res[(i, j)] = res
                deg_r[j] += 1
                deg_l[i] += 1

    many_hits = sum(1 for d in deg_r if d > 0)
    many_targets = {targets[j][0] for j in range(n_r) if deg_r[j] > 0}
    many_lines = {cand_lines[i][0] for i in range(n_l) if deg_l[i] > 0}
    shared_line = (n_r >= 2) and any(d >= 2 for d in deg_l)

    card, match_l, match_r = kuhn_with_konig_certificate(n_l, n_r, adj)
    amb_m, amb_t, f_hit, a_tar, f_miss = dulmage_mendelsohn_ambiguity(n_l, n_r, adj, card, match_l, match_r)

    min_res_tied = False
    canon_targets: set[int] = set()
    canon_lines: set[int] = set()
    canon_pairs_out: tuple[tuple[int, int], ...] = ()
    if compute_canonical and card > 0:
        l_meta = [(x[0], x[4]) for x in cand_lines]
        r_meta = [x[0] for x in targets]
        min_res_tied, pairs = hungarian_min_residual(n_l, n_r, edge_res, l_meta, r_meta, card)
        canon_targets = {targets[j][0] for _, j in pairs}
        canon_lines = {cand_lines[i][0] for i, _ in pairs}
        canon_pairs_out = tuple((targets[j][0], cand_lines[i][0]) for i, j in pairs)

    return {
        "n_targets": n_r,
        "many_hits": many_hits,
        "one_to_one_hits": card,
        "loss": many_hits - card,
        "shared_line": shared_line,
        "amb_matching": amb_m,
        "amb_target_set": amb_t,
        "min_res_tied": min_res_tied,
        "forced_hit": f_hit,
        "ambig_target": a_tar,
        "forced_miss": f_miss,
        "many_targets": many_targets,
        "canon_targets": canon_targets,
        "many_lines": many_lines,
        "canon_lines": canon_lines,
        "canon_pairs": canon_pairs_out,
    }


def quantile_95(vals: list[float]) -> tuple[tuple[float, float] | None, int]:
    inv = BOOT_N - len(vals)
    if not vals:
        return None, inv
    s = sorted(vals)
    n = len(s)
    res = []
    for q in (0.025, 0.975):
        pos = (n - 1) * q
        lo = math.floor(pos)
        hi = math.ceil(pos)
        res.append(s[lo] + (pos - lo) * (s[hi] - s[lo]))
    return (res[0], res[1]), inv


def load_dataset(data_dir: Path | None) -> dict:
    # Step 1: Verify plan.md SHA-256 and ALL 13 input SHA-256 digests BEFORE parsing any CSV row.
    plan_sha = hashlib.sha256(PLAN_FILE.read_bytes()).hexdigest()
    if plan_sha != EXPECTED_PLAN_SHA:
        raise SystemExit(f"Frozen plan.md SHA-256 mismatch: expected {EXPECTED_PLAN_SHA}, got {plan_sha}")

    verified_blobs = {}
    for commit, rel, sha in INPUT_MANIFEST:
        verified_blobs[rel] = fetch_verified_bytes(commit, rel, sha, data_dir)

    # Step 2: Only after all 14 SHA-256 digests pass, decompress and parse CSV tables.
    tables = {rel: decode_gz_csv(raw) for rel, raw in verified_blobs.items()}

    # 1. Propeller exclusion via exact key equality
    bh, brows = tables["experiments/whale-minutes/beats.csv.gz"]
    prop_excluded: set[str] = set()
    for st in STATIONS:
        b_map = {}
        for row in brows:
            if row[bh["recorder"]] == st:
                k = (row[bh["recording"]], row[bh["whale"]])
                if k in b_map:
                    raise AssertionError(f"Duplicate beat key {st} {k}")
                b_map[k] = to_finite(row[bh["power"]])
        wh, wrows = tables[f"experiments/whale-minutes/whales/{st}.csv.gz"]
        w_map = {}
        for row in wrows:
            k = (row[wh["recording"]], row[wh["whale"]])
            if k in w_map:
                raise AssertionError(f"Duplicate whale key {st} {k}")
            w_map[k] = to_finite(row[wh["uneven"]])
        if set(w_map) != set(b_map):
            raise AssertionError(f"Propeller join mismatch for {st}")
        for k, unev in w_map.items():
            if unev >= 8.0 and b_map[k] >= 6.0:
                prop_excluded.add(f"{st}_{k[0]}")

    # 2. Manifest parsing and Union-Find midnight date grouping
    rh, rrows = tables["experiments/echo-version-4/new/atlantic-recordings.csv.gz"]
    manifest_keys: set[str] = set()
    station_set = set(STATIONS)
    uf = UnionFind()
    rec_start_day: dict[str, str] = {}
    manifest_errs: set[str] = set()
    adjacent_pairs: set[tuple[str, str]] = set()

    for row in rrows:
        key = row[rh["recording"]]
        if key in manifest_keys:
            raise AssertionError(f"Duplicate manifest key: {key}")
        manifest_keys.add(key)
        st, stamp = key.rsplit("_", 1)
        if not re.fullmatch(r"\d{8}T\d{6}Z", stamp):
            raise AssertionError(f"Bad timestamp: {key}")
        if st not in station_set:
            continue
        if row[rh["error"]]:
            manifest_errs.add(key)
            continue
        dur = to_finite(row[rh["seconds"]])
        if dur <= 0.0:
            raise AssertionError(f"Bad duration: {key}")
        dt0 = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
        dt1 = dt0 + timedelta(seconds=dur)
        day0 = dt0.replace(hour=0, minute=0, second=0)
        d0_str = day0.strftime("%Y%m%d")
        rec_start_day[key] = d0_str
        uf.add(d0_str)
        cur = day0
        while True:
            nxt = cur + timedelta(days=1)
            if nxt < dt1:
                c_str, n_str = cur.strftime("%Y%m%d"), nxt.strftime("%Y%m%d")
                uf.add(n_str)
                uf.union(c_str, n_str)
                adjacent_pairs.add((c_str, n_str))
                cur = nxt
            else:
                break

    rec_date_group = {k: uf.find(d) for k, d in rec_start_day.items()}
    midnight_links = [f"{a}/{b}" for a, b in sorted(adjacent_pairs)]

    # 3. Echo table
    eh, erows = tables["experiments/found-again/version4.csv.gz"]
    echoes: dict[tuple[str, str], list[tuple[float, float]]] = defaultdict(list)
    for row in erows:
        echoes[(row[eh["recording"]], row[eh["whale"]])].append(
            (to_finite(row[eh["t"]]), to_finite(row[eh["ms"]]))
        )

    # 4. Lines and minutes
    lh, lrows = tables["experiments/echo-version-4/new/atlantic-lines.csv.gz"]
    lines_by_rec: dict[str, list[tuple[int, str, float, float, float, float, int]]] = defaultdict(list)
    err_lines = 0
    for idx, row in enumerate(lrows, 2):
        rec = row[lh["recording"]]
        if rec not in manifest_keys:
            raise AssertionError(f"Line key absent from manifest: {rec}")
        finder = row[lh["finder"]]
        if finder not in ("old", "new"):
            continue
        if rec in manifest_errs:
            err_lines += 1
        if rec in rec_date_group:
            a_flag = int(row[lh["answer"]])
            s_flag = int(row[lh["side"]])
            if a_flag not in (-1, 0, 1) or s_flag not in (-1, 0, 1):
                raise AssertionError(f"Invalid flags: {a_flag}, {s_flag}")
            lbl = 1 if (a_flag == 1 or s_flag == 1) else 0 if (a_flag == 0 or s_flag == 0) else -1
            lines_by_rec[rec].append((
                idx, finder,
                to_finite(row[lh["mid"]]),
                to_finite(row[lh["ms"]]),
                to_finite(row[lh["way"]]),
                to_finite(row[lh["score"]]),
                lbl,
            ))

    mh, mrows = tables["experiments/echo-version-4/new/atlantic-minutes.csv.gz"]
    mins_by_rec: dict[str, list[tuple[int, str, float, float, list[tuple[float, float]]]]] = defaultdict(list)
    err_mins = 0
    below_26 = 0
    seen_rwm: set[tuple[str, str, float]] = set()
    e_miss = e_pair = e_med = 0

    for idx, row in enumerate(mrows, 2):
        rec = row[mh["recording"]]
        if rec not in manifest_keys:
            raise AssertionError(f"Minute key absent from manifest: {rec}")
        if rec in manifest_errs:
            err_mins += 1
        if rec in rec_date_group:
            mid = to_finite(row[mh["mid"]])
            if abs(mid - round(mid)) > 1e-9 or int(round(mid)) % 30 != 0:
                raise AssertionError(f"Bad minute midpoint: {rec} {mid}")
            k3 = (rec, row[mh["whale"]], mid)
            if k3 in seen_rwm:
                raise AssertionError(f"Duplicate minute key: {k3}")
            seen_rwm.add(k3)
            ms = to_finite(row[mh["ms"]])
            if ms >= 26.0:
                p_exp = int(row[mh["pairs"]])
                el = [(t, g) for t, g in echoes.get((rec, row[mh["whale"]]), []) if mid - 30.0 < t < mid + 30.0]
                if not el:
                    e_miss += 1
                else:
                    if len(el) != p_exp:
                        e_pair += 1
                    if abs(sample_median([g for _, g in el]) - ms) > 0.051:
                        e_med += 1
                mins_by_rec[rec].append((idx, row[mh["whale"]], mid, ms, el))
            else:
                below_26 += 1

    prop_in = sorted(set(rec_date_group) & prop_excluded)
    missed_in = sorted(set(rec_date_group) & set(MISSED_PROP_KEYS))

    return {
        "plan_sha": plan_sha,
        "rec_date_group": rec_date_group,
        "lines_by_rec": lines_by_rec,
        "mins_by_rec": mins_by_rec,
        "prop_excluded": prop_excluded,
        "prop_in": prop_in,
        "missed_in": missed_in,
        "midnight_links": midnight_links,
        "manifest_errs": sorted(manifest_errs),
        "err_lines": err_lines,
        "err_mins": err_mins,
        "below_26": below_26,
        "e_miss": e_miss,
        "e_pair": e_pair,
        "e_med": e_med,
    }


def score_cohort(ds: dict, exclude: set[str], pooled: bool, do_boot: bool) -> dict:
    rec_date = ds["rec_date_group"]
    lines_by_rec = ds["lines_by_rec"]
    mins_by_rec = ds["mins_by_rec"]

    active_recs = sorted(k for k in rec_date if k not in exclude and (lines_by_rec[k] or mins_by_rec[k]))
    by_date: dict[str, list[str]] = defaultdict(list)
    for rec in active_recs:
        by_date[rec_date[rec]].append(rec)
    dates = sorted(by_date)

    # Collect adjudicable training labels per date group
    tr_old_d: dict[str, list[int]] = defaultdict(list)
    tr_new_d: dict[str, list[tuple[float, int]]] = defaultdict(list)
    for d in dates:
        for rec in by_date[d]:
            for _lid, f, _mid, _ms, _way, sc, lbl in lines_by_rec[rec]:
                if lbl != -1:
                    if f == "old":
                        tr_old_d[d].append(lbl)
                    else:
                        tr_new_d[d].append((sc, lbl))

    cutoffs: dict[str, float | None] = {}
    for d in dates:
        pool_d = dates if pooled else [x for x in dates if x != d]
        o_list = [b for x in pool_d for b in tr_old_d[x]]
        n_list = [pair for x in pool_d for pair in tr_new_d[x]]
        cutoffs[d] = cutoff_fraction_scan(o_list, n_list)
    abstentions = sum(c is None for c in cutoffs.values())

    # Emit lines & backing stats per recording
    emitted_rec: dict[str, dict[str, list[tuple[int, float, float, float, float]]]] = {}
    back_rec: dict[str, tuple[int, int, int, int, int, int]] = {}
    for rec in active_recs:
        cut = cutoffs[rec_date[rec]]
        em = {"old": [], "new": []}
        v4b = v4l = v4i = v3b = v3l = v3i = 0
        for lid, f, mid, ms, way, sc, lbl in lines_by_rec[rec]:
            if f == "old":
                em["old"].append((lid, mid, ms, way, sc))
                v3i += 1
                if lbl >= 0:
                    v3l += 1
                    v3b += (lbl == 1)
            elif cut is not None and sc >= cut:
                em["new"].append((lid, mid, ms, way, sc))
                v4i += 1
                if lbl >= 0:
                    v4l += 1
                    v4b += (lbl == 1)
        emitted_rec[rec] = em
        back_rec[rec] = (v4b, v4l, v4i, v3b, v3l, v3i)

    # Window centers
    win_targets: dict[tuple[str, float], list] = defaultdict(list)
    for rec in active_recs:
        for t in mins_by_rec[rec]:
            win_targets[(rec, t[2])].append(t)
    wkeys = sorted(win_targets)

    wdata: dict[tuple[str, float], dict] = {}
    line_reuse: dict[tuple[str, str, str], dict[int, set[tuple[str, float]]]] = {
        (g, m, f): defaultdict(set) for g in ("old", "right") for m in ("many", "1to1") for f in ("new", "old")
    }
    parity_reuse: dict[tuple[str, str, str, str], dict[int, set[tuple[str, float]]]] = {
        (p, g, m, f): defaultdict(set)
        for p in ("odd", "even") for g in ("old", "right") for m in ("many", "1to1") for f in ("new", "old")
    }

    for wk in wkeys:
        rec, mid = wk
        tlist = win_targets[wk]
        par = "odd" if int(round(mid)) % 60 == 30 else "even"
        ev = {}
        for g in ("old", "right"):
            for sname, dms in (("0", 0.0), ("up", 40.0), ("dn", -40.0)):
                for f in ("new", "old"):
                    r = evaluate_window(emitted_rec[rec][f], tlist, g, dms, compute_canonical=(sname == "0"))
                    ev[(g, sname, f)] = r
                    if sname == "0":
                        for lid in r["many_lines"]:
                            line_reuse[(g, "many", f)][lid].add(wk)
                            parity_reuse[(par, g, "many", f)][lid].add(wk)
                        for lid in r["canon_lines"]:
                            line_reuse[(g, "1to1", f)][lid].add(wk)
                            parity_reuse[(par, g, "1to1", f)][lid].add(wk)
        wdata[wk] = {
            "rec": rec, "date": rec_date[rec], "dep": rec.rsplit("_", 1)[0],
            "mid": mid, "parity": par, "n": len(tlist),
            "tids": [t[0] for t in tlist], "ev": ev,
        }

    def get_hits(wd: dict, cell: str, sh: str) -> tuple[int, int]:
        g, m = cell.split("_")
        fld = "many_hits" if m == "many" else "one_to_one_hits"
        return wd["ev"][(g, sh, "new")][fld], wd["ev"][(g, sh, "old")][fld]

    def summarize_subset(wl: list[tuple[str, float]]) -> dict:
        nr = sum(wdata[w]["n"] for w in wl)
        cells = {}
        for cell in CELL_NAMES:
            g, m = cell.split("_")
            tk = "many_targets" if m == "many" else "canon_targets"
            a0 = b0 = au = bu = ad = bd = 0
            both = v4o = v3o = nei = 0
            for w in wl:
                wd = wdata[w]
                x0, y0 = get_hits(wd, cell, "0")
                xu, yu = get_hits(wd, cell, "up")
                xd, yd = get_hits(wd, cell, "dn")
                a0 += x0; b0 += y0; au += xu; bu += yu; ad += xd; bd += yd
                s4 = wd["ev"][(g, "0", "new")][tk]
                s3 = wd["ev"][(g, "0", "old")][tk]
                for tid in wd["tids"]:
                    h4, h3 = tid in s4, tid in s3
                    if h4 and h3:
                        both += 1
                    elif h4:
                        v4o += 1
                    elif h3:
                        v3o += 1
                    else:
                        nei += 1
            cells[cell] = {
                "n": nr, "v4_0": a0, "v3_0": b0, "v4_u": au, "v3_u": bu, "v4_d": ad, "v3_d": bd,
                "gain": 100.0 * (a0 - b0) / nr if nr else None,
                "up_diff": 100.0 * (au - bu) / nr if nr else None,
                "dn_diff": 100.0 * (ad - bd) / nr if nr else None,
                "net_up": 100.0 * ((a0 - au) - (b0 - bu)) / nr if nr else None,
                "net_sym": 100.0 * ((a0 - 0.5 * (au + ad)) - (b0 - 0.5 * (bu + bd))) / nr if nr else None,
                "both": both, "v4_only": v4o, "v3_only": v3o, "neither": nei,
            }
        return {"nw": len(wl), "nr": nr, "cells": cells}

    def summarize_amb(wl: list[tuple[str, float]]) -> dict:
        out = {}
        for g in ("old", "right"):
            for f in ("new", "old"):
                acc = Counter()
                for w in wl:
                    r = wdata[w]["ev"][(g, "0", f)]
                    acc["windows"] += 1
                    acc["hit_windows"] += int(r["one_to_one_hits"] >= 1)
                    acc["loss_windows"] += int(r["loss"] > 0)
                    acc["loss_rows"] += r["loss"]
                    acc["shared_line_windows"] += int(r["shared_line"])
                    acc["ambig_matching_windows"] += int(r["amb_matching"])
                    acc["ambig_target_set_windows"] += int(r["amb_target_set"])
                    acc["min_res_tied_windows"] += int(r["min_res_tied"])
                    acc["forced_hit"] += r["forced_hit"]
                    acc["ambig_target"] += r["ambig_target"]
                    acc["forced_miss"] += r["forced_miss"]
                out[(g, f)] = dict(acc)
        return out

    # Direct draw-by-draw bootstrap (distinct from analyze.py's weighted-nz implementation)
    def direct_bootstrap(unit_keys: list, win_unit_map: dict, rec_unit_map: dict | None, subsets: tuple[str, ...], do_decomp: bool) -> dict:
        # Build per-unit list of integer tuples directly
        u_idx = {u: i for i, u in enumerate(unit_keys)}
        m = len(unit_keys)
        # unit_data[s][i] = [n, (v4_0,v3_0,v4_u,v3_u,v4_d,v3_d) * 4]
        u_rows = {s: [[0] * (1 + 6 * len(CELL_NAMES)) for _ in range(m)] for s in subsets}
        for w in wkeys:
            if w not in win_unit_map:
                continue
            i = u_idx[win_unit_map[w]]
            wd = wdata[w]
            tags = ["all", "single" if wd["n"] == 1 else "multi", wd["parity"]]
            for s in tags:
                if s not in u_rows:
                    continue
                row = u_rows[s][i]
                row[0] += wd["n"]
                for ci, cell in enumerate(CELL_NAMES):
                    base = 1 + 6 * ci
                    x0, y0 = get_hits(wd, cell, "0")
                    xu, yu = get_hits(wd, cell, "up")
                    xd, yd = get_hits(wd, cell, "dn")
                    row[base] += x0
                    row[base + 1] += y0
                    row[base + 2] += xu
                    row[base + 3] += yu
                    row[base + 4] += xd
                    row[base + 5] += yd

        u_back = None
        if rec_unit_map is not None:
            u_back = [[0, 0, 0, 0] for _ in range(m)]
            for rec in active_recs:
                i = u_idx[rec_unit_map[rec]]
                b = back_rec[rec]
                u_back[i][0] += b[0]
                u_back[i][1] += b[1]
                u_back[i][2] += b[3]
                u_back[i][3] += b[4]

        rng = random.Random(BOOT_SEED)
        d_gain = {(s, c): [] for s in subsets for c in CELL_NAMES}
        d_nup = {(s, c): [] for s in subsets for c in CELL_NAMES}
        d_nsym = {(s, c): [] for s in subsets for c in CELL_NAMES}
        d_back: list[float] = []
        d_specs = (
            ("geom_under_many", "right_many", "old_many"),
            ("geom_under_1to1", "right_1to1", "old_1to1"),
            ("assign_under_old", "old_1to1", "old_many"),
            ("assign_under_right", "right_1to1", "right_many"),
            ("combined", "right_1to1", "old_many"),
        )
        d_decomp = {k: [] for k, _, _ in d_specs} if do_decomp else {}

        for _ in range(BOOT_N):
            chosen = [rng.randrange(m) for _ in range(m)]
            all_g = {}
            for s in subsets:
                tbl = u_rows[s]
                n_tot = 0
                for idx in chosen:
                    n_tot += tbl[idx][0]
                if n_tot == 0:
                    continue
                for ci, cell in enumerate(CELL_NAMES):
                    base = 1 + 6 * ci
                    a0 = b0 = au = bu = ad = bd = 0
                    for idx in chosen:
                        r = tbl[idx]
                        if r[0]:
                            a0 += r[base]; b0 += r[base + 1]
                            au += r[base + 2]; bu += r[base + 3]
                            ad += r[base + 4]; bd += r[base + 5]
                    gval = 100.0 * (a0 - b0) / n_tot
                    d_gain[(s, cell)].append(gval)
                    d_nup[(s, cell)].append(100.0 * ((a0 - au) - (b0 - bu)) / n_tot)
                    d_nsym[(s, cell)].append(100.0 * ((a0 - 0.5 * (au + ad)) - (b0 - 0.5 * (bu + bd))) / n_tot)
                    if s == "all" and do_decomp:
                        all_g[cell] = gval
            if do_decomp and len(all_g) == len(CELL_NAMES):
                for dk, hi, lo in d_specs:
                    d_decomp[dk].append(all_g[hi] - all_g[lo])
            if u_back is not None:
                v4b = v4l = v3b = v3l = 0
                for idx in chosen:
                    b = u_back[idx]
                    v4b += b[0]; v4l += b[1]; v3b += b[2]; v3l += b[3]
                if v4l and v3l:
                    d_back.append(100.0 * (v4b / v4l - v3b / v3l))

        out = {
            "gain": {k: quantile_95(v) for k, v in d_gain.items()},
            "net_up": {k: quantile_95(v) for k, v in d_nup.items()},
            "net_sym": {k: quantile_95(v) for k, v in d_nsym.items()},
        }
        if u_back is not None:
            out["backing"] = quantile_95(d_back)
        if do_decomp:
            out["decomp"] = {k: quantile_95(v) for k, v in d_decomp.items()}
        return out

    single_w = [w for w in wkeys if wdata[w]["n"] == 1]
    multi_w = [w for w in wkeys if wdata[w]["n"] >= 2]
    odd_w = [w for w in wkeys if wdata[w]["parity"] == "odd"]
    even_w = [w for w in wkeys if wdata[w]["parity"] == "even"]

    boot = {}
    if do_boot:
        boot["date"] = direct_bootstrap(
            dates, {w: wdata[w]["date"] for w in wkeys}, {r: rec_date[r] for r in active_recs},
            ("all", "single", "multi", "odd", "even"), True
        )
        boot["rec"] = direct_bootstrap(
            active_recs, {w: wdata[w]["rec"] for w in wkeys}, {r: r for r in active_recs},
            ("all", "single", "multi", "odd", "even"), False
        )
        bw_a = direct_bootstrap(wkeys, {w: w for w in wkeys}, None, ("all",), False)
        bw_s = direct_bootstrap(single_w, {w: w for w in single_w}, None, ("single",), False)
        bw_m = direct_bootstrap(multi_w, {w: w for w in multi_w}, None, ("multi",), False)
        boot["win"] = {
            "gain": {**bw_a["gain"], **bw_s["gain"], **bw_m["gain"]},
            "net_up": {**bw_a["net_up"], **bw_s["net_up"], **bw_m["net_up"]},
            "net_sym": {**bw_a["net_sym"], **bw_s["net_sym"], **bw_m["net_sym"]},
        }

    tb = [sum(back_rec[r][k] for r in active_recs) for k in range(6)]
    b_delta = 100.0 * (tb[0] / tb[1] - tb[3] / tb[4]) if tb[1] and tb[4] else None

    rows_by_d = Counter()
    for w in wkeys:
        rows_by_d[wdata[w]["date"]] += wdata[w]["n"]
    dom_d = min(dates, key=lambda d: (-rows_by_d[d], d))

    reuse = {}
    for k, mp in line_reuse.items():
        nh = len(mp)
        nm = sum(1 for ws in mp.values() if len(ws) >= 2)
        reuse[k] = (nh, nm, 100.0 * nm / nh if nh else 0.0)
    par_max = max((sum(1 for ws in mp.values() if len(ws) >= 2) for mp in parity_reuse.values()), default=0)

    mult = {
        "k1": summarize_subset([w for w in wkeys if wdata[w]["n"] == 1]),
        "k2": summarize_subset([w for w in wkeys if wdata[w]["n"] == 2]),
        "k3": summarize_subset([w for w in wkeys if wdata[w]["n"] == 3]),
        "k4plus": summarize_subset([w for w in wkeys if wdata[w]["n"] >= 4]),
    }

    dep_out = {}
    for dep in sorted(STATIONS):
        dw = [w for w in wkeys if wdata[w]["dep"] == dep]
        dep_out[dep] = {
            "agg": summarize_subset(dw),
            "multi_w": sum(1 for w in dw if wdata[w]["n"] >= 2),
            "amb": summarize_amb(dw),
        }

    return {
        "n_dates": len(dates),
        "n_dates_with_min": sum(1 for d in dates if rows_by_d[d] > 0),
        "n_recs": len(active_recs),
        "abstentions": abstentions,
        "dom_date": dom_d,
        "dom_rows": rows_by_d[dom_d],
        "back": {
            "v4_b": tb[0], "v4_l": tb[1], "v4_i": tb[2], "v4_u": tb[2] - tb[1],
            "v3_b": tb[3], "v3_l": tb[4], "v3_i": tb[5], "v3_u": tb[5] - tb[4],
            "delta": b_delta,
        },
        "all": summarize_subset(wkeys),
        "single": summarize_subset(single_w),
        "multi": summarize_subset(multi_w),
        "odd": summarize_subset(odd_w),
        "even": summarize_subset(even_w),
        "mult": mult,
        "amb_all": summarize_amb(wkeys),
        "amb_single": summarize_amb(single_w),
        "amb_multi": summarize_amb(multi_w),
        "dep": dep_out,
        "reuse": reuse,
        "par_max": par_max,
        "boot": boot,
    }


def s_fmt(x: float | None) -> str:
    return "NA" if x is None else f"{x:+.3f}"


def p_fmt(a: int, b: int) -> str:
    return "NA" if b == 0 else f"{100.0 * a / b:.3f}"


def ci_fmt(pair: tuple[tuple[float, float] | None, int]) -> str:
    b, inv = pair
    return f"NA (inv={inv})" if b is None else f"[{b[0]:+.3f}, {b[1]:+.3f}] (inv={inv})"


def ci_w(pair: tuple[tuple[float, float] | None, int]) -> float | None:
    b, _ = pair
    return None if b is None else (b[1] - b[0])


def check_5251_gate_values(vals: dict) -> list[str]:
    req = {
        "prop_recs": 6, "prop_lines": 745, "prop_mins": 3, "missed_props": 0,
        "dates": 108, "dates_with_min": 49, "recs": 115, "abst": 0,
        "nw": 429, "nw_single": 298, "nw_multi": 131,
        "n": 736, "v4": 333, "v3": 236, "gain_s": "+13.179",
        "both": 196, "v4_only": 137, "v3_only": 40, "neither": 363,
        "ci_lo": "+6.194", "ci_hi": "+22.240", "ci_inv": 0,
        "bk_v4_b": 1003, "bk_v4_l": 1410, "bk_v4_i": 2178,
        "bk_v3_b": 561, "bk_v3_l": 791, "bk_v3_i": 1078,
        "bk_d_s": "+0.212", "bk_ci_lo": "-4.024", "bk_ci_hi": "+4.365", "bk_ci_inv": 0,
        "dom": "20190616", "nd_n": 649, "nd_v4": 290, "nd_v3": 194, "nd_gain_s": "+14.792",
        "nd_bk_v4_b": 956, "nd_bk_v4_l": 1344, "nd_bk_v3_b": 520, "nd_bk_v3_l": 734, "nd_bk_d_s": "+0.286",
    }
    return [f"{k}: got {vals.get(k)!r}, expected {v!r}" for k, v in req.items() if vals.get(k) != v]


def run_independent_self_tests() -> bool:
    """Independent synthetic test suite exercising Fraction cutoffs, Union-Find midnight
    grouping, Kuhn + Konig vertex-cover certificate, Dulmage-Mendelsohn + Tarjan SCC
    ambiguity checks, Hungarian + Murty residual-tie resolution (including Astra's exact
    counterexample for both old and right geometries), and fail-closed baseline gating.
    """
    # 1. Exact Fraction cutoff non-leakage & minimum-20 abstention
    o_tr = [1] * 15 + [0] * 5
    n_tr = [(2.0, 1)] * 20 + [(1.0, 0)] * 20
    o_h = [1] * 30 + [0] * 10
    assert cutoff_fraction_scan(o_tr, n_tr) == 2.0
    assert cutoff_fraction_scan(o_tr + o_h, n_tr + [(1.0, 1)] * 40) == 1.0
    assert cutoff_fraction_scan(o_tr + o_h, n_tr + [(1.0, 0)] * 40) == 2.0
    assert cutoff_fraction_scan(o_tr[:19], n_tr) is None

    # 2. Union-Find transitive midnight grouping (earliest date root)
    uf = UnionFind()
    for d in ("20200707", "20200708", "20200709", "20200710"):
        uf.add(d)
    uf.union("20200708", "20200709")
    uf.union("20200707", "20200708")
    assert uf.find("20200709") == "20200707"
    assert uf.find("20200710") == "20200710"

    # 3. 1-to-1 loss and target-subset ambiguity (1 line matches 2 targets)
    t_pair = [
        (2, "0", 60.0, 100.0, [(55.0, 100.0), (65.0, 100.0)]),
        (3, "1", 60.0, 101.0, [(55.0, 101.0), (65.0, 101.0)]),
    ]
    r1 = evaluate_window([(10, 60.0, 101.0, 0.0, 5.0)], t_pair, "right", 0.0, True)
    assert r1["many_hits"] == 2 and r1["one_to_one_hits"] == 1 and r1["loss"] == 1
    assert r1["shared_line"] and r1["amb_matching"] and r1["amb_target_set"]
    assert r1["forced_hit"] == 0 and r1["ambig_target"] == 2 and r1["forced_miss"] == 0
    assert not r1["min_res_tied"] and r1["canon_pairs"] == ((2, 10),)

    # 4. K_{2,2} alternating swap cycle (Tarjan SCC detects cycle; target set unambiguous)
    r2 = evaluate_window([(10, 60.0, 101.0, 0.0, 5.0), (11, 60.0, 101.5, 0.0, 4.0)], t_pair, "right", 0.0, True)
    assert r2["one_to_one_hits"] == 2 and r2["loss"] == 0
    assert r2["amb_matching"] and not r2["amb_target_set"]
    assert r2["forced_hit"] == 2 and r2["ambig_target"] == 0 and not r2["min_res_tied"]

    # 5. Unique matching (zero ambiguity) vs V_free line multiplicity (single target, 2 lines)
    t_one = [(7, "0", 60.0, 100.0, [(55.0, 100.0), (65.0, 100.0)])]
    ru = evaluate_window([(10, 60.0, 101.0, 0.0, 5.0)], t_one, "right", 0.0, True)
    assert ru["one_to_one_hits"] == 1 and not ru["amb_matching"] and not ru["amb_target_set"]
    rv = evaluate_window([(10, 60.0, 101.0, 0.0, 5.0), (11, 60.0, 102.0, 0.0, 6.0)], t_one, "right", 0.0, True)
    assert rv["one_to_one_hits"] == 1 and rv["amb_matching"] and not rv["amb_target_set"] and not rv["min_res_tied"]

    # 6. Per-echo slope test: old misses, right hits
    t_sl = [(4, "0", 60.0, 85.0, [(40.0, 80.0), (45.0, 85.0), (50.0, 90.0)])]
    assert evaluate_window([(20, 60.0, 101.0, 1.0, 5.0)], t_sl, "old", 0.0, True)["many_hits"] == 0
    assert evaluate_window([(20, 60.0, 101.0, 1.0, 5.0)], t_sl, "right", 0.0, True)["many_hits"] == 1

    # 7. Exact residual-tie counterexample (Astra):
    # mid=60, targets ID 2,3 at 100,102 ms (9 constant echoes t=52..60);
    # lines ID 2,3,4 slope 0 with (ms, score) = (99,10), (102,1), (105,10).
    # Card=2, min sum_residual=3 ms, two optimal matchings of score 11; canonical=((2,2),(3,3)).
    astra_t = [
        (2, "0", 60.0, 100.0, [(float(t), 100.0) for t in range(52, 61)]),
        (3, "1", 60.0, 102.0, [(float(t), 102.0) for t in range(52, 61)]),
    ]
    astra_l = [
        (2, 60.0, 99.0, 0.0, 10.0),
        (3, 60.0, 102.0, 0.0, 1.0),
        (4, 60.0, 105.0, 0.0, 10.0),
    ]
    for geom in ("old", "right"):
        ra = evaluate_window(astra_l, astra_t, geom, 0.0, True)
        assert ra["one_to_one_hits"] == 2
        assert ra["min_res_tied"] is True
        assert ra["canon_pairs"] == ((2, 2), (3, 3)), f"Astra counterexample failed ({geom}): {ra['canon_pairs']}"

    # Asymmetric-score variant: L4 score=12 forces ((2,3),(3,4)) at res=3 without picking illegal ((2,2),(3,4)) at res=4
    astra_l2 = [
        (2, 60.0, 99.0, 0.0, 10.0),
        (3, 60.0, 102.0, 0.0, 1.0),
        (4, 60.0, 105.0, 0.0, 12.0),
    ]
    for geom in ("old", "right"):
        rb = evaluate_window(astra_l2, astra_t, geom, 0.0, True)
        assert rb["one_to_one_hits"] == 2
        assert rb["min_res_tied"] is True
        assert rb["canon_pairs"] == ((2, 3), (3, 4)), f"Asymmetric variant failed ({geom}): {rb['canon_pairs']}"

    # 7b. Strict 1e-9 boundary tests with binary-exact delta = 1100 * 2**-40 (> 1e-9)
    delta = 1100 * 2**-40
    assert delta > 1e-9
    b1_t = [
        (2, "0", 60.0, 100.0, [(float(t), 100.0) for t in range(52, 61)]),
        (3, "1", 60.0, 120.0, [(float(t), 120.0) for t in range(52, 61)]),
    ]
    b1_l = [
        (2, 60.0, 101.0, 0.0, 1.0),
        (3, 60.0, 101.0, 0.0, 2.0),
        (4, 60.0, 101.0 + delta, 0.0, 10.0),
        (5, 60.0, 121.0, 0.0, 5.0),
    ]
    b2_t = [(2, "0", 60.0, 100.0, [(float(t), 100.0) for t in range(52, 61)])]
    b2_l = [
        (2, 60.0, 101.0, 0.0, 1.0),
        (3, 60.0, 101.0, 0.0, 1.0 + delta),
    ]
    for geom in ("old", "right"):
        r_b1 = evaluate_window(b1_l, b1_t, geom, 0.0, True)
        assert r_b1["one_to_one_hits"] == 2 and r_b1["min_res_tied"] is True
        assert r_b1["canon_pairs"] == ((2, 3), (3, 5)), f"Boundary test 1 failed ({geom}): {r_b1['canon_pairs']}"
        r_b2 = evaluate_window(b2_l, b2_t, geom, 0.0, True)
        assert r_b2["one_to_one_hits"] == 1 and r_b2["min_res_tied"] is True
        assert r_b2["canon_pairs"] == ((2, 3),), f"Boundary test 2 failed ({geom}): {r_b2['canon_pairs']}"

    # 8. Fail-closed baseline gate rejects even a 0.001 pp CI drift
    ok_v = {
        "prop_recs": 6, "prop_lines": 745, "prop_mins": 3, "missed_props": 0,
        "dates": 108, "dates_with_min": 49, "recs": 115, "abst": 0,
        "nw": 429, "nw_single": 298, "nw_multi": 131,
        "n": 736, "v4": 333, "v3": 236, "gain_s": "+13.179",
        "both": 196, "v4_only": 137, "v3_only": 40, "neither": 363,
        "ci_lo": "+6.194", "ci_hi": "+22.240", "ci_inv": 0,
        "bk_v4_b": 1003, "bk_v4_l": 1410, "bk_v4_i": 2178,
        "bk_v3_b": 561, "bk_v3_l": 791, "bk_v3_i": 1078,
        "bk_d_s": "+0.212", "bk_ci_lo": "-4.024", "bk_ci_hi": "+4.365", "bk_ci_inv": 0,
        "dom": "20190616", "nd_n": 649, "nd_v4": 290, "nd_v3": 194, "nd_gain_s": "+14.792",
        "nd_bk_v4_b": 956, "nd_bk_v4_l": 1344, "nd_bk_v3_b": 520, "nd_bk_v3_l": 734, "nd_bk_d_s": "+0.286",
    }
    assert check_5251_gate_values(ok_v) == []
    assert len(check_5251_gate_values(dict(ok_v, ci_lo="+6.195"))) == 1
    return True


def verify_baseline_5251_gate(ds: dict) -> None:
    """Strictly verify #5447 echo integrity and exact #5251 old_many + backing baseline
    BEFORE scoring any new cell (old_1to1, right_many, right_1to1, +/-40 ms).
    Fails closed on any discrepancy.
    """
    if ds["e_miss"] != 0 or ds["e_pair"] != 0 or ds["e_med"] != 0:
        raise SystemExit(
            f"INCONCLUSIVE: #5447 echo integrity gate failed "
            f"(missing={ds['e_miss']}, pair_mismatch={ds['e_pair']}, median_mismatch={ds['e_med']})"
        )

    def old_many_baseline(exclude: set[str], do_boot: bool) -> dict:
        rd = ds["rec_date_group"]
        lbr = ds["lines_by_rec"]
        mbr = ds["mins_by_rec"]
        recs = sorted(k for k in rd if k not in exclude and (lbr[k] or mbr[k]))
        by_d: dict[str, list[str]] = defaultdict(list)
        for k in recs:
            by_d[rd[k]].append(k)
        dates = sorted(by_d)
        o_d: dict[str, list[int]] = defaultdict(list)
        n_d: dict[str, list[tuple[float, int]]] = defaultdict(list)
        for d in dates:
            for k in by_d[d]:
                for _lid, f, _m, _ms, _w, sc, lb in lbr[k]:
                    if lb != -1:
                        if f == "old":
                            o_d[d].append(lb)
                        else:
                            n_d[d].append((sc, lb))

        per_d = {}
        abst = 0
        wcnt: Counter = Counter()
        for d in dates:
            cut = cutoff_fraction_scan(
                [b for x in dates if x != d for b in o_d[x]],
                [pr for x in dates if x != d for pr in n_d[x]],
            )
            if cut is None:
                abst += 1
            st = Counter()
            for k in by_d[d]:
                em = {"old": [], "new": []}
                for _lid, f, mid, ms, way, sc, lb in lbr[k]:
                    if f == "old" or (cut is not None and sc >= cut):
                        em[f].append((mid, ms, way))
                        st[f"{f}_i"] += 1
                        if lb >= 0:
                            st[f"{f}_l"] += 1
                            st[f"{f}_b"] += int(lb == 1)
                for _idx, _wh, mid_t, ms_t, _el in mbr[k]:
                    wcnt[(k, mid_t)] += 1
                    h3 = any(-20.0 <= mid_t - lm <= 20.0 and -4.0 < (lms + lway * (mid_t - lm) - 1.0 - ms_t) < 4.0
                             for lm, lms, lway in em["old"])
                    h4 = any(-20.0 <= mid_t - lm <= 20.0 and -4.0 < (lms + lway * (mid_t - lm) - 1.0 - ms_t) < 4.0
                             for lm, lms, lway in em["new"])
                    st["n"] += 1
                    st["v3"] += int(h3)
                    st["v4"] += int(h4)
                    st["both" if (h3 and h4) else "v4_only" if h4 else "v3_only" if h3 else "neither"] += 1
            per_d[d] = st

        tot = Counter()
        for st in per_d.values():
            tot.update(st)
        dom = min(dates, key=lambda d: (-per_d[d]["n"], d))
        g_ci = (None, 0)
        b_ci = (None, 0)
        if do_boot:
            rng = random.Random(BOOT_SEED)
            rows_d = [per_d[d] for d in dates]
            m = len(rows_d)
            g_vals: list[float] = []
            b_vals: list[float] = []
            for _ in range(BOOT_N):
                chosen = [rng.randrange(m) for _ in range(m)]
                sn = sv4 = sv3 = b4 = l4 = b3 = l3 = 0
                for idx in chosen:
                    s = rows_d[idx]
                    sn += s["n"]; sv4 += s["v4"]; sv3 += s["v3"]
                    b4 += s["new_b"]; l4 += s["new_l"]; b3 += s["old_b"]; l3 += s["old_l"]
                if sn:
                    g_vals.append(100.0 * (sv4 - sv3) / sn)
                if l4 and l3:
                    b_vals.append(100.0 * (b4 / l4 - b3 / l3))
            g_ci = quantile_95(g_vals)
            b_ci = quantile_95(b_vals)
        return {
            "dates": len(dates), "dates_with_min": sum(1 for st in per_d.values() if st["n"] > 0),
            "recs": len(recs), "abst": abst,
            "nw": len(wcnt), "nw_single": sum(1 for c in wcnt.values() if c == 1),
            "nw_multi": sum(1 for c in wcnt.values() if c >= 2),
            "tot": tot, "dom": dom, "g_ci": g_ci, "b_ci": b_ci,
        }

    bm = old_many_baseline(ds["prop_excluded"], do_boot=True)
    dom = bm["dom"]
    dom_recs = {k for k, d in ds["rec_date_group"].items() if d == dom}
    bn = old_many_baseline(ds["prop_excluded"] | dom_recs, do_boot=False)
    tm, tn = bm["tot"], bn["tot"]
    gm = 100.0 * (tm["v4"] - tm["v3"]) / tm["n"] if tm["n"] else None
    dm = 100.0 * (tm["new_b"] / tm["new_l"] - tm["old_b"] / tm["old_l"]) if (tm["new_l"] and tm["old_l"]) else None
    gn = 100.0 * (tn["v4"] - tn["v3"]) / tn["n"] if tn["n"] else None
    dn = 100.0 * (tn["new_b"] / tn["new_l"] - tn["old_b"] / tn["old_l"]) if (tn["new_l"] and tn["old_l"]) else None

    vals = {
        "prop_recs": len(ds["prop_in"]),
        "prop_lines": sum(len(ds["lines_by_rec"][k]) for k in ds["prop_in"]),
        "prop_mins": sum(len(ds["mins_by_rec"][k]) for k in ds["prop_in"]),
        "missed_props": len(ds["missed_in"]),
        "dates": bm["dates"], "dates_with_min": bm["dates_with_min"], "recs": bm["recs"], "abst": bm["abst"],
        "nw": bm["nw"], "nw_single": bm["nw_single"], "nw_multi": bm["nw_multi"],
        "n": tm["n"], "v4": tm["v4"], "v3": tm["v3"], "gain_s": s_fmt(gm),
        "both": tm["both"], "v4_only": tm["v4_only"], "v3_only": tm["v3_only"], "neither": tm["neither"],
        "ci_lo": s_fmt(bm["g_ci"][0][0]) if bm["g_ci"][0] else "NA",
        "ci_hi": s_fmt(bm["g_ci"][0][1]) if bm["g_ci"][0] else "NA",
        "ci_inv": bm["g_ci"][1],
        "bk_v4_b": tm["new_b"], "bk_v4_l": tm["new_l"], "bk_v4_i": tm["new_i"],
        "bk_v3_b": tm["old_b"], "bk_v3_l": tm["old_l"], "bk_v3_i": tm["old_i"],
        "bk_d_s": s_fmt(dm),
        "bk_ci_lo": s_fmt(bm["b_ci"][0][0]) if bm["b_ci"][0] else "NA",
        "bk_ci_hi": s_fmt(bm["b_ci"][0][1]) if bm["b_ci"][0] else "NA",
        "bk_ci_inv": bm["b_ci"][1],
        "dom": dom, "nd_n": tn["n"], "nd_v4": tn["v4"], "nd_v3": tn["v3"], "nd_gain_s": s_fmt(gn),
        "nd_bk_v4_b": tn["new_b"], "nd_bk_v4_l": tn["new_l"],
        "nd_bk_v3_b": tn["old_b"], "nd_bk_v3_l": tn["old_l"], "nd_bk_d_s": s_fmt(dn),
    }
    errs = check_5251_gate_values(vals)
    if errs:
        raise SystemExit("INCONCLUSIVE: #5251 baseline reproduction gate failed before new scoring: " + "; ".join(errs))


def rebuild_expected_lines(data_dir: Path | None) -> list[str]:
    self_test_ok = run_independent_self_tests()
    ds = load_dataset(data_dir)

    # Hard pre-scoring gate: verify #5447 echo integrity and exact #5251 old_many reproduction
    # BEFORE evaluating any new cell (old_1to1, right_many, right_1to1, +/-40 ms).
    verify_baseline_5251_gate(ds)

    sc = score_cohort(ds, ds["prop_excluded"], pooled=False, do_boot=True)
    dom = sc["dom_date"]
    dom_recs = {k for k, d in ds["rec_date_group"].items() if d == dom}
    nd = score_cohort(ds, ds["prop_excluded"] | dom_recs, pooled=False, do_boot=True)
    un = score_cohort(ds, set(), pooled=False, do_boot=True)
    pl = score_cohort(ds, ds["prop_excluded"], pooled=True, do_boot=False)

    om = sc["all"]["cells"]["old_many"]
    om_ci, om_inv = sc["boot"]["date"]["gain"][("all", "old_many")]
    bk = sc["back"]
    bk_ci, bk_inv = sc["boot"]["date"]["backing"]
    nd_om = nd["all"]["cells"]["old_many"]
    nd_bk = nd["back"]

    full_vals = {
        "prop_recs": len(ds["prop_in"]),
        "prop_lines": sum(len(ds["lines_by_rec"][k]) for k in ds["prop_in"]),
        "prop_mins": sum(len(ds["mins_by_rec"][k]) for k in ds["prop_in"]),
        "missed_props": len(ds["missed_in"]),
        "dates": sc["n_dates"], "dates_with_min": sc["n_dates_with_min"],
        "recs": sc["n_recs"], "abst": sc["abstentions"],
        "nw": sc["all"]["nw"], "nw_single": sc["single"]["nw"], "nw_multi": sc["multi"]["nw"],
        "n": om["n"], "v4": om["v4_0"], "v3": om["v3_0"], "gain_s": s_fmt(om["gain"]),
        "both": om["both"], "v4_only": om["v4_only"], "v3_only": om["v3_only"], "neither": om["neither"],
        "ci_lo": s_fmt(om_ci[0]) if om_ci else "NA",
        "ci_hi": s_fmt(om_ci[1]) if om_ci else "NA",
        "ci_inv": om_inv,
        "bk_v4_b": bk["v4_b"], "bk_v4_l": bk["v4_l"], "bk_v4_i": bk["v4_i"],
        "bk_v3_b": bk["v3_b"], "bk_v3_l": bk["v3_l"], "bk_v3_i": bk["v3_i"],
        "bk_d_s": s_fmt(bk["delta"]),
        "bk_ci_lo": s_fmt(bk_ci[0]) if bk_ci else "NA",
        "bk_ci_hi": s_fmt(bk_ci[1]) if bk_ci else "NA",
        "bk_ci_inv": bk_inv,
        "dom": dom, "nd_n": nd_om["n"], "nd_v4": nd_om["v4_0"], "nd_v3": nd_om["v3_0"],
        "nd_gain_s": s_fmt(nd_om["gain"]),
        "nd_bk_v4_b": nd_bk["v4_b"], "nd_bk_v4_l": nd_bk["v4_l"],
        "nd_bk_v3_b": nd_bk["v3_b"], "nd_bk_v3_l": nd_bk["v3_l"], "nd_bk_d_s": s_fmt(nd_bk["delta"]),
    }
    base_ok = len(check_5251_gate_values(full_vals)) == 0
    if not base_ok:
        raise SystemExit("INCONCLUSIVE: full-cohort old_many diverged from pre-scoring #5251 gate")
    echo_ok = ds["e_miss"] == 0 and ds["e_pair"] == 0 and ds["e_med"] == 0

    r1_dci, r1_dinv = sc["boot"]["date"]["gain"][("all", "right_1to1")]
    r1_nci, r1_ninv = sc["boot"]["date"]["net_up"][("all", "right_1to1")]
    r1_rci, r1_rinv = sc["boot"]["rec"]["gain"][("all", "right_1to1")]
    nd_r1 = nd["all"]["cells"]["right_1to1"]

    adeq = (
        base_ok and echo_ok and sc["n_dates_with_min"] >= 20
        and sc["abstentions"] == 0 and nd["abstentions"] == 0
        and max(r1_dinv, r1_ninv, r1_rinv, bk_inv) <= 500
    )
    g1 = r1_dci is not None and r1_dci[0] > 0.0
    g2 = r1_nci is not None and r1_nci[0] > 0.0
    g3 = r1_rci is not None and r1_rci[0] > 0.0
    g4 = nd_r1["gain"] is not None and nd_r1["gain"] > 0.0 and nd_r1["net_up"] is not None and nd_r1["net_up"] > 0.0
    gb1 = bk_ci is not None and bk_ci[0] > -3.0
    gb2 = nd_bk["delta"] is not None and nd_bk["delta"] > -3.0

    if not adeq:
        mv = jv = "INCONCLUSIVE"
    else:
        if g1 and g2 and g3 and g4:
            mv = "MATCH_GAIN_SURVIVES"
        elif (r1_dci is not None and r1_dci[1] <= 0.0) or (r1_nci is not None and r1_nci[1] <= 0.0):
            mv = "MATCH_GAIN_FAILS"
        else:
            mv = "MATCH_GAIN_MIXED"
        if mv == "MATCH_GAIN_SURVIVES" and gb1 and gb2:
            jv = "ADVANTAGE"
        elif mv == "MATCH_GAIN_FAILS" or (bk_ci is not None and bk_ci[1] <= -3.0):
            jv = "AGAINST_ADVANTAGE"
        else:
            jv = "INCONCLUSIVE"

    out: list[str] = []
    emit = out.append

    emit("[PROVENANCE]")
    emit(f"PLAN_SHA256={ds['plan_sha']}")
    emit(f"INPUT_SHA256_VERIFIED={len(INPUT_MANIFEST)}/{len(INPUT_MANIFEST)} PASS")
    emit(f"SELF_TEST={'PASS' if self_test_ok else 'FAIL'}")
    emit(f"BOOTSTRAP_SEED={BOOT_SEED} DRAWS={BOOT_N}")

    emit("")
    emit("[COHORT_AND_INTEGRITY]")
    emit(f"MANIFEST_ERRORS recordings={len(ds['manifest_errs'])} lines={ds['err_lines']} minutes={ds['err_mins']}")
    emit(f"MIDNIGHT_LINKS={','.join(ds['midnight_links']) or 'none'}")
    emit(
        f"PROPELLER_EXCLUSIONS recordings={len(ds['prop_in'])} "
        f"lines={sum(len(ds['lines_by_rec'][k]) for k in ds['prop_in'])} "
        f"minutes={sum(len(ds['mins_by_rec'][k]) for k in ds['prop_in'])}"
    )
    emit(f"PROPELLER_KEYS={','.join(ds['prop_in'])}")
    emit(f"KNOWN_MISSED_PROPELLERS_IN_SCOPE={len(ds['missed_in'])}")
    emit(f"MINUTES_BELOW_26MS_DROPPED={ds['below_26']}")
    emit(
        f"ECHO_INTEGRITY missing={ds['e_miss']} pair_mismatch={ds['e_pair']} "
        f"median_mismatch={ds['e_med']} status={'PASS' if echo_ok else 'FAIL'}"
    )
    emit(
        f"SCREENED_COHORT dates={sc['n_dates']} dates_with_minutes={sc['n_dates_with_min']} "
        f"active_recordings={sc['n_recs']} abstentions={sc['abstentions']} rows={sc['all']['nr']}"
    )
    emit(
        f"WINDOW_CENTERS total={sc['all']['nw']} single={sc['single']['nw']} "
        f"multi={sc['multi']['nw']} single_rows={sc['single']['nr']} multi_rows={sc['multi']['nr']}"
    )
    emit(
        "MULTIPLICITY_BUCKETS "
        + " ".join(f"{k}=({sc['mult'][k]['nw']}w,{sc['mult'][k]['nr']}r)" for k in ("k1", "k2", "k3", "k4plus"))
    )
    emit(
        f"ISSUED_LINES v4_issued={bk['v4_i']} v4_labelled={bk['v4_l']} v4_backed={bk['v4_b']} v4_unadj={bk['v4_u']} "
        f"v3_issued={bk['v3_i']} v3_labelled={bk['v3_l']} v3_backed={bk['v3_b']} v3_unadj={bk['v3_u']}"
    )

    emit("")
    emit("[BASELINE_REPRODUCTION_5251]")
    emit(
        f"OLD_MANY_HITS v4={om['v4_0']}/{om['n']} ({p_fmt(om['v4_0'], om['n'])}%) "
        f"v3={om['v3_0']}/{om['n']} ({p_fmt(om['v3_0'], om['n'])}%) "
        f"gain={s_fmt(om['gain'])}pp date_ci={ci_fmt(sc['boot']['date']['gain'][('all', 'old_many')])}"
    )
    emit(f"OLD_MANY_VENN both={om['both']} v4_only={om['v4_only']} v3_only={om['v3_only']} neither={om['neither']}")
    emit(
        f"BACKING_RATE v4={bk['v4_b']}/{bk['v4_l']} ({p_fmt(bk['v4_b'], bk['v4_l'])}%) "
        f"v3={bk['v3_b']}/{bk['v3_l']} ({p_fmt(bk['v3_b'], bk['v3_l'])}%) "
        f"delta={s_fmt(bk['delta'])}pp date_ci={ci_fmt(sc['boot']['date']['backing'])} "
        f"rec_ci={ci_fmt(sc['boot']['rec']['backing'])}"
    )
    emit(
        f"DOMINANT_DATE_REFIT_5251 date={dom} rows={nd_om['n']} "
        f"v4={nd_om['v4_0']}/{nd_om['n']} v3={nd_om['v3_0']}/{nd_om['n']} "
        f"gain={s_fmt(nd_om['gain'])}pp back_v4={nd_bk['v4_b']}/{nd_bk['v4_l']} "
        f"back_v3={nd_bk['v3_b']}/{nd_bk['v3_l']} back_delta={s_fmt(nd_bk['delta'])}pp"
    )
    emit(f"BASELINE_REPRODUCTION_GATE={'PASS' if base_ok else 'FAIL'}")

    emit("")
    emit("[PRIMARY_2X2_SCREENED]")
    for cell in CELL_NAMES:
        c = sc["all"]["cells"][cell]
        dp = sc["boot"]["date"]["gain"][("all", cell)]
        rp = sc["boot"]["rec"]["gain"][("all", cell)]
        wp = sc["boot"]["win"]["gain"][("all", cell)]
        dw, rw, ww = ci_w(dp), ci_w(rp), ci_w(wp)
        rr = f"{rw / dw:.3f}" if (dw and rw is not None) else "NA"
        wr = f"{ww / dw:.3f}" if (dw and ww is not None) else "NA"
        emit(
            f"CELL {cell} v4={c['v4_0']}/{c['n']} ({p_fmt(c['v4_0'], c['n'])}%) "
            f"v3={c['v3_0']}/{c['n']} ({p_fmt(c['v3_0'], c['n'])}%) "
            f"gain={s_fmt(c['gain'])}pp date_ci={ci_fmt(dp)} rec_ci={ci_fmt(rp)} "
            f"win_naive_ci={ci_fmt(wp)} width_ratio_rec_vs_date={rr} width_ratio_win_vs_date={wr}"
        )
        emit(f"CELL_VENN {cell} both={c['both']} v4_only={c['v4_only']} v3_only={c['v3_only']} neither={c['neither']}")

    emit("")
    emit("[FACTOR_DECOMPOSITION]")
    for dk, hi_c, lo_c in (
        ("geom_under_many", "right_many", "old_many"),
        ("geom_under_1to1", "right_1to1", "old_1to1"),
        ("assign_under_old", "old_1to1", "old_many"),
        ("assign_under_right", "right_1to1", "right_many"),
        ("combined", "right_1to1", "old_many"),
    ):
        hi, lo = sc["all"]["cells"][hi_c], sc["all"]["cells"][lo_c]
        emit(
            f"DECOMP {dk} ({hi_c}-{lo_c}) dv4_rows={hi['v4_0'] - lo['v4_0']:+d} "
            f"dv3_rows={hi['v3_0'] - lo['v3_0']:+d} dgain={hi['gain'] - lo['gain']:+.3f}pp "
            f"date_ci={ci_fmt(sc['boot']['date']['decomp'][dk])}"
        )

    emit("")
    emit("[AMBIGUITY_AND_ASSIGNMENT]")
    for sname, ad in (("all", sc["amb_all"]), ("single", sc["amb_single"]), ("multi", sc["amb_multi"])):
        for g in ("old", "right"):
            for f, fl in (("new", "v4"), ("old", "v3")):
                a = ad[(g, f)]
                emit(
                    f"AMBIG stratum={sname} geom={g} finder={fl} "
                    f"windows={a['windows']} hit_windows={a['hit_windows']} "
                    f"loss_windows={a['loss_windows']} loss_rows={a['loss_rows']} "
                    f"shared_line_windows={a['shared_line_windows']} "
                    f"ambig_matching_windows={a['ambig_matching_windows']} "
                    f"ambig_target_set_windows={a['ambig_target_set_windows']} "
                    f"min_res_tied_windows={a['min_res_tied_windows']} "
                    f"rows_forced_hit={a['forced_hit']} rows_ambig_target={a['ambig_target']} "
                    f"rows_forced_miss={a['forced_miss']}"
                )

    emit("")
    emit("[STRATA_MULTIPLICITY]")
    for sname in ("single", "multi"):
        for cell in CELL_NAMES:
            c = sc[sname]["cells"][cell]
            emit(
                f"STRATUM {sname} {cell} windows={sc[sname]['nw']} "
                f"v4={c['v4_0']}/{c['n']} ({p_fmt(c['v4_0'], c['n'])}%) "
                f"v3={c['v3_0']}/{c['n']} ({p_fmt(c['v3_0'], c['n'])}%) "
                f"gain={s_fmt(c['gain'])}pp "
                f"date_ci={ci_fmt(sc['boot']['date']['gain'][(sname, cell)])} "
                f"rec_ci={ci_fmt(sc['boot']['rec']['gain'][(sname, cell)])} "
                f"win_naive_ci={ci_fmt(sc['boot']['win']['gain'][(sname, cell)])}"
            )
    for bname in ("k1", "k2", "k3", "k4plus"):
        b = sc["mult"][bname]
        for cell in CELL_NAMES:
            c = b["cells"][cell]
            emit(
                f"MULT {bname} {cell} windows={b['nw']} "
                f"v4={c['v4_0']}/{c['n']} ({p_fmt(c['v4_0'], c['n'])}%) "
                f"v3={c['v3_0']}/{c['n']} ({p_fmt(c['v3_0'], c['n'])}%) "
                f"gain={s_fmt(c['gain'])}pp"
            )

    emit("")
    emit("[SHIFT_CONTROLS_40MS]")
    for sname in ("all", "single", "multi"):
        for cell in CELL_NAMES:
            c = sc[sname]["cells"][cell]
            emit(
                f"SHIFT {sname} {cell} n={c['n']} "
                f"up40_v4={c['v4_u']} up40_v3={c['v3_u']} up40_diff={s_fmt(c['up_diff'])}pp "
                f"dn40_v4={c['v4_d']} dn40_v3={c['v3_d']} dn40_diff={s_fmt(c['dn_diff'])}pp "
                f"net_up={s_fmt(c['net_up'])}pp "
                f"net_up_date_ci={ci_fmt(sc['boot']['date']['net_up'][(sname, cell)])} "
                f"net_up_rec_ci={ci_fmt(sc['boot']['rec']['net_up'][(sname, cell)])} "
                f"net_sym={s_fmt(c['net_sym'])}pp "
                f"net_sym_date_ci={ci_fmt(sc['boot']['date']['net_sym'][(sname, cell)])}"
            )

    emit("")
    emit("[DOMINANT_DATE_REMOVED_REFIT]")
    emit(
        f"NO_DOM_COHORT removed_date={dom} removed_rows={sc['dom_rows']} "
        f"dates={nd['n_dates']} dates_with_minutes={nd['n_dates_with_min']} "
        f"active_recordings={nd['n_recs']} abstentions={nd['abstentions']} "
        f"windows={nd['all']['nw']} single_w={nd['single']['nw']} "
        f"multi_w={nd['multi']['nw']} rows={nd['all']['nr']}"
    )
    emit(
        f"NO_DOM_BACKING v4={nd_bk['v4_b']}/{nd_bk['v4_l']} v3={nd_bk['v3_b']}/{nd_bk['v3_l']} "
        f"delta={s_fmt(nd_bk['delta'])}pp date_ci={ci_fmt(nd['boot']['date']['backing'])} "
        f"rec_ci={ci_fmt(nd['boot']['rec']['backing'])}"
    )
    for sname in ("all", "single", "multi"):
        for cell in CELL_NAMES:
            c = nd[sname]["cells"][cell]
            emit(
                f"NO_DOM {sname} {cell} v4={c['v4_0']}/{c['n']} ({p_fmt(c['v4_0'], c['n'])}%) "
                f"v3={c['v3_0']}/{c['n']} ({p_fmt(c['v3_0'], c['n'])}%) "
                f"gain={s_fmt(c['gain'])}pp "
                f"date_ci={ci_fmt(nd['boot']['date']['gain'][(sname, cell)])} "
                f"rec_ci={ci_fmt(nd['boot']['rec']['gain'][(sname, cell)])} "
                f"win_naive_ci={ci_fmt(nd['boot']['win']['gain'][(sname, cell)])} "
                f"up40_v4={c['v4_u']} up40_v3={c['v3_u']} dn40_v4={c['v4_d']} dn40_v3={c['v3_d']} "
                f"net_up={s_fmt(c['net_up'])}pp "
                f"net_up_date_ci={ci_fmt(nd['boot']['date']['net_up'][(sname, cell)])}"
            )
    for g in ("old", "right"):
        for f, fl in (("new", "v4"), ("old", "v3")):
            a = nd["amb_all"][(g, f)]
            emit(
                f"NO_DOM_AMBIG geom={g} finder={fl} loss_windows={a['loss_windows']} "
                f"loss_rows={a['loss_rows']} ambig_matching_windows={a['ambig_matching_windows']} "
                f"ambig_target_set_windows={a['ambig_target_set_windows']}"
            )

    emit("")
    emit("[OVERLAP_AND_PARITY_SUBGRIDS]")
    for g in ("old", "right"):
        for m in ("many", "1to1"):
            for f, fl in (("new", "v4"), ("old", "v3")):
                nh, nm, pct = sc["reuse"][(g, m, f)]
                emit(
                    f"CROSS_WINDOW_REUSE geom={g} mode={m} finder={fl} "
                    f"lines_hitting_ge1_win={nh} lines_hitting_ge2_win={nm} share={pct:.3f}%"
                )
    emit(f"PARITY_SUBGRID_MAX_CROSS_WINDOW_REUSE={sc['par_max']}")
    for par in ("odd", "even"):
        for cell in CELL_NAMES:
            c = sc[par]["cells"][cell]
            emit(
                f"PARITY {par} {cell} windows={sc[par]['nw']} "
                f"v4={c['v4_0']}/{c['n']} ({p_fmt(c['v4_0'], c['n'])}%) "
                f"v3={c['v3_0']}/{c['n']} ({p_fmt(c['v3_0'], c['n'])}%) "
                f"gain={s_fmt(c['gain'])}pp "
                f"date_ci={ci_fmt(sc['boot']['date']['gain'][(par, cell)])} "
                f"rec_ci={ci_fmt(sc['boot']['rec']['gain'][(par, cell)])}"
            )

    emit("")
    emit("[SECONDARY_CONTEXT]")
    ub = un["back"]
    emit(
        f"UNSCREENED_COHORT dates={un['n_dates']} dates_with_minutes={un['n_dates_with_min']} "
        f"active_recordings={un['n_recs']} abstentions={un['abstentions']} rows={un['all']['nr']} "
        f"back_v4={ub['v4_b']}/{ub['v4_l']} back_v3={ub['v3_b']}/{ub['v3_l']} "
        f"back_delta={s_fmt(ub['delta'])}pp date_ci={ci_fmt(un['boot']['date']['backing'])}"
    )
    for cell in CELL_NAMES:
        c = un["all"]["cells"][cell]
        emit(
            f"UNSCREENED {cell} v4={c['v4_0']}/{c['n']} ({p_fmt(c['v4_0'], c['n'])}%) "
            f"v3={c['v3_0']}/{c['n']} ({p_fmt(c['v3_0'], c['n'])}%) "
            f"gain={s_fmt(c['gain'])}pp date_ci={ci_fmt(un['boot']['date']['gain'][('all', cell)])}"
        )
    pb = pl["back"]
    emit(
        f"POOLED_COHORT rows={pl['all']['nr']} abstentions={pl['abstentions']} "
        f"back_v4={pb['v4_b']}/{pb['v4_l']} back_v3={pb['v3_b']}/{pb['v3_l']} "
        f"back_delta={s_fmt(pb['delta'])}pp"
    )
    for cell in CELL_NAMES:
        c = pl["all"]["cells"][cell]
        emit(
            f"POOLED {cell} v4={c['v4_0']}/{c['n']} ({p_fmt(c['v4_0'], c['n'])}%) "
            f"v3={c['v3_0']}/{c['n']} ({p_fmt(c['v3_0'], c['n'])}%) gain={s_fmt(c['gain'])}pp"
        )
    for dep in sorted(STATIONS):
        d = sc["dep"][dep]
        om_d = d["agg"]["cells"]["old_many"]
        r1_d = d["agg"]["cells"]["right_1to1"]
        emit(
            f"DEPLOYMENT {dep} windows={d['agg']['nw']} multi_w={d['multi_w']} rows={om_d['n']} "
            f"old_many_v4={om_d['v4_0']} old_many_v3={om_d['v3_0']} old_many_gain={s_fmt(om_d['gain'])}pp "
            f"right_1to1_v4={r1_d['v4_0']} right_1to1_v3={r1_d['v3_0']} right_1to1_gain={s_fmt(r1_d['gain'])}pp "
            f"right_1to1_loss_v4={d['amb'][('right', 'new')]['loss_rows']} "
            f"right_1to1_loss_v3={d['amb'][('right', 'old')]['loss_rows']}"
        )

    emit("")
    emit("[VERDICTS]")
    emit(f"GATE_ADEQUACY={'PASS' if adeq else 'FAIL'}")
    emit(f"GATE_RIGHT_1TO1_RAW_DATE_CI_GT_0={'PASS' if g1 else 'FAIL'}")
    emit(f"GATE_RIGHT_1TO1_NET_UP40_DATE_CI_GT_0={'PASS' if g2 else 'FAIL'}")
    emit(f"GATE_RIGHT_1TO1_RAW_REC_CI_GT_0={'PASS' if g3 else 'FAIL'}")
    emit(f"GATE_RIGHT_1TO1_NO_DOMINANT_REFIT_GT_0={'PASS' if g4 else 'FAIL'}")
    emit(f"GATE_BACKING_DATE_CI_GT_MINUS3={'PASS' if gb1 else 'FAIL'}")
    emit(f"GATE_BACKING_NO_DOMINANT_GT_MINUS3={'PASS' if gb2 else 'FAIL'}")
    emit(f"MATCH_VERDICT={mv}")
    emit(f"JOINT_VERDICT={jv}")

    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent verifier for Atlantic echo assignment audit.")
    parser.add_argument("--self-test", action="store_true", help="Run independent synthetic unit tests only.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(os.environ["WHALES_DATA_DIR"]) if os.environ.get("WHALES_DATA_DIR") else None,
        help="Optional directory mirroring repository relative input paths (defaults to $WHALES_DATA_DIR or Git blobs).",
    )
    args = parser.parse_args()

    if args.self_test:
        assert run_independent_self_tests()
        print("RECOUNT SELF_TEST PASS")
        return 0

    if not SUMMARY_FILE.exists():
        print(f"ERROR: {SUMMARY_FILE} not found", file=sys.stderr)
        return 1

    expected = rebuild_expected_lines(args.data_dir)
    actual_raw = SUMMARY_FILE.read_bytes()
    actual = actual_raw.decode("utf-8").splitlines()

    total_lines = len(actual)
    mismatches = 0
    if len(expected) != total_lines:
        print(f"LINE COUNT MISMATCH: summary.txt has {total_lines} lines, recount produced {len(expected)}", file=sys.stderr)
        mismatches += abs(len(expected) - total_lines)

    checked = 0
    for lineno, (a_line, e_line) in enumerate(zip(actual, expected), 1):
        checked += 1
        if a_line != e_line:
            mismatches += 1
            if mismatches <= 10:
                print(f"MISMATCH line {lineno}:\n  summary: {a_line}\n  recount: {e_line}", file=sys.stderr)

    exact_bytes = actual_raw == ("\n".join(expected) + "\n").encode("utf-8")
    if not exact_bytes and mismatches == 0:
        print("ERROR: trailing newline or byte encoding mismatch", file=sys.stderr)
        mismatches += 1

    non_empty = sum(1 for ln in actual if ln.strip())
    if mismatches > 0:
        print(f"RECOUNT FAIL: checked={checked}/{total_lines} mismatches={mismatches}", file=sys.stderr)
        return 1

    print(
        f"RECOUNT PASS: verified={checked}/{total_lines} lines ({non_empty}/{non_empty} non-empty, "
        f"100.0% coverage, 0 skips, 0 mismatches, exact_bytes=True, konig_certified=True)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
