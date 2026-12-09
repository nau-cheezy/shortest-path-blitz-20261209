"""Fastest single-source shortest path solver (Shortest Path Blitz).

Reads one test case -- ``N M Q``, then ``M`` directed edges ``u v w``
(non-negative integer weights, vertices numbered from 0), then ``Q``
queries ``s t`` -- and writes one line per query: the shortest distance
from ``s`` to ``t``, or ``-1`` when ``t`` is unreachable.

Why it is fast enough for the brief's limits (N <= 25,000, M <= 60,000,
Q <= 50,000, total reach <= 160,000, 1.65 s per test):

* The graph is stored once in flat CSR lists (``neighbors``/``weights``
  plus ``offsets``), so each search walks contiguous slices.
* Dijkstra runs once per distinct source that needs a search, with the
  queries grouped by source; a query with ``s == t`` is answered ``0``
  without a search, and a source with no outgoing edge is skipped.
* Each search stops as soon as all of its targets are settled, and only
  the distances touched by that search are reset afterwards, so the
  ``O(N)`` reset never dominates.
* Exact integer arithmetic throughout (``INF = 2**60``, above the
  longest possible path of ~2.5e16), so answers above 2**53 stay exact.

Input comes from stdin by default; in harness mode it reads
``/input/<id>.in`` (auto-detected when exactly one ``.in`` file is
present, or pass the case id as the first argument) and writes
``/output/<id>.out``.
"""

import os
import sys
from heapq import heappop, heappush
from itertools import islice

INF = 1 << 60


def solve(data):
    tokens = map(int, data.split())
    n, m, q = next(tokens), next(tokens), next(tokens)

    edges = list(islice(zip(tokens, tokens, tokens), m))
    offsets = [0] * (n + 1)
    for u, _, _ in edges:
        offsets[u + 1] += 1

    for u in range(n):
        offsets[u + 1] += offsets[u]

    neighbors = [0] * m
    weights = [0] * m
    cursor = offsets[:-1]
    for u, v, weight in edges:
        i = cursor[u]
        neighbors[i] = v
        weights[i] = weight
        cursor[u] = i + 1
    del edges, cursor

    answers = [-1] * q
    queries_by_source = {}
    for i, (source, target) in enumerate(islice(zip(tokens, tokens), q)):
        if source == target:
            answers[i] = 0
        elif offsets[source] != offsets[source + 1]:
            queries_by_source.setdefault(source, []).append((target, i))
    del tokens

    dist = [INF] * n
    # One Dijkstra run per distinct source; queries sharing a source
    # share the search, and the search ends once every target of this
    # source is settled (see the `break` inside the loop below).
    for source, queries in queries_by_source.items():
        # Targets not yet settled by this search.
        remaining = {target for target, _ in queries}
        dist[source] = 0
        touched = [source]
        heap = [(0, source)]

        while heap:
            cost, u = heappop(heap)
            if cost != dist[u]:
                continue

            if u in remaining:
                remaining.remove(u)
                if not remaining:
                    break

            for i in range(offsets[u], offsets[u + 1]):
                v = neighbors[i]
                candidate = cost + weights[i]
                old = dist[v]
                if candidate < old:
                    if old == INF:
                        touched.append(v)
                    dist[v] = candidate
                    heappush(heap, (candidate, v))

        for target, i in queries:
            cost = dist[target]
            if cost != INF:
                answers[i] = cost

        # Reset only vertices discovered by this search.
        for u in touched:
            dist[u] = INF

    return ("\n".join(map(str, answers)) + "\n").encode() if answers else b""


def read_case():
    case_id = sys.argv[1] if len(sys.argv) > 1 else None
    if case_id is not None:
        if not case_id or "/" in case_id:
            raise ValueError("Expected a case ID without a path")
        try:
            with open(f"/input/{case_id}.in", "rb") as source:
                return case_id, source.read()
        except FileNotFoundError:
            pass

    try:
        with os.scandir("/input") as entries:
            names = [
                entry.name for entry in entries
                if entry.name.endswith(".in") and entry.is_file()
            ]
    except FileNotFoundError:
        names = []

    if not names:
        return None, sys.stdin.buffer.read()
    if case_id is not None:
        raise FileNotFoundError(f"/input/{case_id}.in")
    if len(names) != 1:
        raise ValueError("Expected exactly one .in file in /input")

    name = names[0]
    with open(f"/input/{name}", "rb") as source:
        return name[:-3], source.read()


def main():
    case_id, data = read_case()
    result = solve(data)
    if case_id is None:
        sys.stdout.buffer.write(result)
    else:
        os.makedirs("/output", exist_ok=True)
        with open(f"/output/{case_id}.out", "wb") as destination:
            destination.write(result)


if __name__ == "__main__":
    main()
