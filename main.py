"""Shortest Path Blitz - exact multi-query Dijkstra solver.

Reads one case from the input directory and writes the answers to the
output directory. The grader hands those directories over as
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR (which are /input and /output
inside its container); the /input and /output paths are the fallback
for a plain local run. Python 3.13, standard library only, no network,
deterministic: the same input always produces the same bytes.

Method: group the queries by source and run one Dijkstra per distinct
source (binary heap, exact integers), stopping as soon as every target
that source was asked about has been settled. Queries that repeat a
(s, t) pair share one answer; s == t is answered 0 without a search.
Distances are kept in one reusable array stamped by run id, so a case
with many sources never pays for a fresh N-entry list per source.
"""

import os
from heapq import heappop, heappush


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        raw = fh.read()
    nums = list(map(int, raw.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    ans = ["-1"] * q

    if m == 0:
        # No edges at all: only s == t is reachable.
        it = iter(nums[3:])
        for qi, (s, t) in enumerate(zip(it, it)):
            if s == t:
                ans[qi] = "0"
    else:
        # Adjacency as lists of (neighbour, weight) tuples. Parallel
        # edges are kept as-is: Dijkstra's strict relaxation picks the
        # lightest one, and keeping only the first or last would be wrong.
        # The zip(it, it, it) idiom walks the flat int list three at a
        # time; measured faster than manual index arithmetic.
        adj = [[] for _ in range(n)]
        it = iter(nums[3:3 + 3 * m])
        for u, v, w in zip(it, it, it):
            adj[u].append((v, w))

        # Group queries by source; s == t is answered 0 right away.
        by_src = {}
        it = iter(nums[3 + 3 * m:])
        for qi, (s, t) in enumerate(zip(it, it)):
            if s == t:
                ans[qi] = "0"
            else:
                lst = by_src.get(s)
                if lst is None:
                    by_src[s] = [(qi, t)]
                else:
                    lst.append((qi, t))

        if by_src:
            dist = [0] * n
            seen = [0] * n
            run = 0
            push = heappush
            pop = heappop
            for s, qlist in by_src.items():
                run += 1
                # One entry per distinct target, holding every query
                # index that asked for it, so repeated pairs cost one
                # search and one distance.
                targets = {}
                for qi, t in qlist:
                    lst = targets.get(t)
                    if lst is None:
                        targets[t] = [qi]
                    else:
                        lst.append(qi)
                remaining = len(targets)
                dist[s] = 0
                seen[s] = run
                heap = [(0, s)]
                while heap:
                    d, u = pop(heap)
                    if d != dist[u]:
                        continue  # stale heap entry, superseded
                    tg = targets.get(u)
                    if tg is not None:
                        del targets[u]
                        sd = str(d)
                        for qi in tg:
                            ans[qi] = sd
                        remaining -= 1
                        if not remaining:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if seen[v] != run or nd < dist[v]:
                            seen[v] = run
                            dist[v] = nd
                            push(heap, (nd, v))
                # Any target left in targets is unreachable from s;
                # its answers stay "-1" as initialised above.

    out_name = name.rsplit(".", 1)[0] + ".out"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(ans))
        fh.write("\n")


main()
