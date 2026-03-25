# Question D - Solution Report (English)

## 1. Problem Restatement
For each root `r` of a tree with `n` nodes:
- Consider all subsets of `k` distinct nodes.
- Compute the LCA of each subset in the rooted tree.
- Let `S_r` be the set of distinct LCA nodes obtained.
- Define cuteness `C(r) = |S_r|`.

We must compute:

`Answer = sum_{r=1..n} C(r)`

for each test case.

## 2. Key Observation
Fix a root `r` and a node `x`.

`x` can appear as an LCA of some `k`-node subset **iff** the subtree of `x` (under root `r`) has at least `k` nodes:

`subtree_size_r(x) >= k`

Why:
- If subtree size is at least `k`, choose any `k-1` nodes from subtree of `x` and include `x` itself.  
  LCA is exactly `x`.
- If subtree size is smaller than `k`, no `k` nodes are all descendants of `x`, so `x` cannot be their LCA.

Therefore:

`C(r) = count of nodes x with subtree_size_r(x) >= k`.

So total answer can be rewritten by swapping sums:

`Answer = sum_{x=1..n} good_roots(x)`

where `good_roots(x)` is number of roots `r` such that `subtree_size_r(x) >= k`.

## 3. Counting Good Roots for One Node
Fix node `x`.

If we remove `x`, the tree splits into components, one per neighbor of `x`.
Let `s` be the size of one such neighbor-side component.

If root `r` lies in that component, then:

`subtree_size_r(x) = n - s`.

So `x` is valid for such roots iff:

`n - s >= k`  <=>  `s <= n - k`.

Hence roots in components with `s > n-k` are bad for `x`.

So:

`good_roots(x) = n - sum(s for neighbor-sides with s > n-k)`.

Then:

`Answer = sum_x good_roots(x)`.

## 4. How to Get Each Neighbor-Side Size in O(1)
Root the tree once at node `1`, compute:
- `parent[u]`
- `sz[u]` = subtree size of `u` under this fixed root.

For node `x` and neighbor `y`:
- If `y` is a child of `x`, side size is `sz[y]`.
- If `y` is parent of `x`, side size is `n - sz[x]`.

So all side sizes are available in O(1) per edge direction.

## 5. Complexity
- Building parent/subtree sizes: `O(n)`
- Summing bad sides for all nodes: each edge considered constant times => `O(n)`
- Total per test case: `O(n)`
- Memory: `O(n)`

This satisfies large constraints (e.g., total `n` up to about `2e5`).

## 6. Implementation
See:
- `questionD/solution.py`

Run:

```bash
python questionD/solution.py < input.txt > output.txt
```

