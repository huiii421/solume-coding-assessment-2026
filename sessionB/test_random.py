#!/usr/bin/env python3
"""
Random stress test for Question D solution.

Usage:
  python questionD/test_random.py
  python questionD/test_random.py --max-n 11 --cases-per-n 200 --seed 42
"""

import argparse
import itertools
import random
import subprocess
import sys
from collections import deque
from pathlib import Path


def lca_of_set(nodes, parent, depth):
    nodes = list(nodes)
    cur = nodes[0]
    for x in nodes[1:]:
        a, b = cur, x
        while depth[a] > depth[b]:
            a = parent[a]
        while depth[b] > depth[a]:
            b = parent[b]
        while a != b:
            a = parent[a]
            b = parent[b]
        cur = a
    return cur


def brute_answer(n, k, edges):
    g = [[] for _ in range(n + 1)]
    for u, v in edges:
        g[u].append(v)
        g[v].append(u)

    all_k_subsets = list(itertools.combinations(range(1, n + 1), k))
    ans = 0

    for r in range(1, n + 1):
        parent = [0] * (n + 1)
        depth = [0] * (n + 1)
        q = deque([r])
        parent[r] = -1

        while q:
            u = q.popleft()
            for v in g[u]:
                if v == parent[u]:
                    continue
                parent[v] = u
                depth[v] = depth[u] + 1
                q.append(v)

        seen_lcas = set()
        for subset in all_k_subsets:
            seen_lcas.add(lca_of_set(subset, parent, depth))
        ans += len(seen_lcas)

    return ans


def random_tree(n, rng):
    edges = []
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        edges.append((u, v))
    return edges


def build_case_blob(cases):
    lines = [str(len(cases))]
    for n, k, edges in cases:
        lines.append(f"{n} {k}")
        for u, v in edges:
            lines.append(f"{u} {v}")
    return "\n".join(lines) + "\n"


def run_solution(solution_path, inp):
    proc = subprocess.run(
        [sys.executable, str(solution_path)],
        input=inp.encode(),
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Solution exited with code {proc.returncode}\n"
            f"stderr:\n{proc.stderr.decode(errors='replace')}"
        )
    out_text = proc.stdout.decode().strip()
    if not out_text:
        return []
    return [int(x) for x in out_text.split()]


def run_stress(max_n, cases_per_n, seed, solution_path):
    rng = random.Random(seed)
    cases = []
    expected = []

    for n in range(2, max_n + 1):
        for _ in range(cases_per_n):
            edges = random_tree(n, rng)
            for k in range(1, n + 1):
                want = brute_answer(n, k, edges)
                cases.append((n, k, edges))
                expected.append(want)

    inp = build_case_blob(cases)
    actual = run_solution(solution_path, inp)

    if len(actual) != len(expected):
        print("Output count mismatch!")
        print(f"Expected {len(expected)} lines, got {len(actual)} lines.")
        return False, len(expected)

    for i, (a, e) in enumerate(zip(actual, expected)):
        if a != e:
            n, k, edges = cases[i]
            print("Mismatch found!")
            print(f"case_index={i}, n={n}, k={k}, seed={seed}")
            print("edges:")
            for u, v in edges:
                print(u, v)
            print(f"solution={a}, brute={e}")
            return False, len(expected)

    return True, len(expected)


def main():
    parser = argparse.ArgumentParser(description="Random stress test for Question D.")
    parser.add_argument("--max-n", type=int, default=10, help="Maximum n for brute force checks.")
    parser.add_argument("--cases-per-n", type=int, default=100, help="Random trees tested per n.")
    parser.add_argument("--seed", type=int, default=20260325, help="Random seed.")
    parser.add_argument(
        "--solution",
        type=str,
        default=str(Path(__file__).with_name("solution.py")),
        help="Path to solution.py to be validated.",
    )
    args = parser.parse_args()

    solution_path = Path(args.solution)
    if not solution_path.exists():
        print(f"Solution file not found: {solution_path}")
        return 1

    ok, checks = run_stress(args.max_n, args.cases_per_n, args.seed, solution_path)
    if ok:
        print(f"All tests passed. Total checks: {checks}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
