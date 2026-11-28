"""Data structures written for this project (no heapq / no library DSU).

MinHeap  - binary min-heap used by Dijkstra and Prim (Module B / F baseline).
DSU      - disjoint-set union with path compression + union by size (Kruskal).
Both keep operation counters so the experiments can report them.
Owner: Member 1 (Zainab Tariq).
"""


class MinHeap:
    """Binary min-heap of (key, item) tuples compared lexicographically."""

    __slots__ = ("a", "comparisons", "moves", "pushes", "pops")

    def __init__(self):
        self.a = []
        self.comparisons = 0
        self.moves = 0
        self.pushes = 0
        self.pops = 0

    def __len__(self):
        return len(self.a)

    def push(self, entry):
        a = self.a
        self.pushes += 1
        a.append(entry)
        i = len(a) - 1
        while i > 0:
            p = (i - 1) >> 1
            self.comparisons += 1
            if a[i] < a[p]:
                a[i], a[p] = a[p], a[i]
                self.moves += 2
                i = p
            else:
                break

    def pop(self):
        a = self.a
        if not a:
            raise IndexError("pop from empty MinHeap")
        self.pops += 1
        top = a[0]
        last = a.pop()
        if a:
            a[0] = last
            self.moves += 1
            i, n = 0, len(a)
            while True:
                l = 2 * i + 1
                if l >= n:
                    break
                r = l + 1
                c = l
                if r < n:
                    self.comparisons += 1
                    if a[r] < a[l]:
                        c = r
                self.comparisons += 1
                if a[c] < a[i]:
                    a[c], a[i] = a[i], a[c]
                    self.moves += 2
                    i = c
                else:
                    break
        return top


class DSU:
    """Disjoint-set union over 0..n-1 (path compression, union by size)."""

    __slots__ = ("parent", "size", "find_steps", "unions")

    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.find_steps = 0
        self.unions = 0

    def find(self, x):
        p = self.parent
        root = x
        while p[root] != root:
            root = p[root]
            self.find_steps += 1
        while p[x] != root:          # path compression
            p[x], x = root, p[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.unions += 1
        return True


def merge_sort(items, key, stats=None):
    """Stable top-down merge sort; counts key comparisons / element moves.

    stats: optional dict with keys 'comparisons' and 'moves' that is updated.
    """
    if stats is None:
        stats = {"comparisons": 0, "moves": 0}
    keys = [key(x) for x in items]
    n = len(items)
    idx = list(range(n))
    buf = [0] * n

    def rec(lo, hi):
        if hi - lo < 2:
            return
        mid = (lo + hi) >> 1
        rec(lo, mid)
        rec(mid, hi)
        i, j, k = lo, mid, lo
        cmp_ = 0
        while i < mid and j < hi:
            cmp_ += 1
            if keys[idx[j]] < keys[idx[i]]:
                buf[k] = idx[j]
                j += 1
            else:
                buf[k] = idx[i]
                i += 1
            k += 1
        while i < mid:
            buf[k] = idx[i]; i += 1; k += 1
        while j < hi:
            buf[k] = idx[j]; j += 1; k += 1
        idx[lo:hi] = buf[lo:hi]
        stats["comparisons"] += cmp_
        stats["moves"] += hi - lo

    # recursion depth is only log2(n): safe for large inputs
    rec(0, n)
    return [items[i] for i in idx]
