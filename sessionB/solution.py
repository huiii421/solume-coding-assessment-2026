#!/usr/bin/env python3
"""
Question D - Tree, TREE!!!

Compute total cuteness over all roots:
For each root r, cuteness(r) = number of distinct nodes that can appear as
LCA of some k-node subset.

Input:
  t
  for each test:
    n k
    n-1 lines of edges u v

Output:
  one integer per test case
"""

import sys


def solve() -> None:
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return

    t = data[0]
    idx = 1
    out = []

    for _ in range(t):
        n = data[idx]
        k = data[idx + 1]
        idx += 2

        g = [[] for _ in range(n + 1)]
        for _ in range(n - 1):
            u = data[idx]
            v = data[idx + 1]
            idx += 2
            g[u].append(v)
            g[v].append(u)

        # Fast exits for extreme k.
        if k == 1:
            out.append(str(n * n))
            continue
        if k == n:
            out.append(str(n))
            continue

        # Root once at node 1 to compute parent[] and subtree sizes sz[].
        parent = [0] * (n + 1)
        order = []
        stack = [1]
        parent[1] = -1

        while stack:
            u = stack.pop()
            order.append(u)
            for v in g[u]:
                if v == parent[u]:
                    continue
                parent[v] = u
                stack.append(v)

        sz = [1] * (n + 1)
        for u in reversed(order):
            for v in g[u]:
                if v == parent[u]:
                    continue
                sz[u] += sz[v]

        # For a fixed node x, let s be component size on each neighbor side
        # after removing x. For roots in that side, subtree_r(x) = n - s.
        # x can be an LCA iff subtree_r(x) >= k, i.e. s <= n - k.
        # So "bad" roots are all roots in sides where s > n - k.
        limit = n - k
        total = 0

        for x in range(1, n + 1):
            bad_roots = 0
            px = parent[x]
            for y in g[x]:
                if y == px:
                    side_size = n - sz[x]
                else:
                    side_size = sz[y]
                if side_size > limit:
                    bad_roots += side_size
            good_roots = n - bad_roots
            total += good_roots

        out.append(str(total))

    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    solve()

