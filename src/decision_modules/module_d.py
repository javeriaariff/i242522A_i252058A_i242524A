"""Module D: emergency queue. One alarm is released per tick, chosen by urgency
among the alarms that have arrived (arrival tick <= current tick).
Urgency: priority descending, then tick ascending, then alarm_id ascending.
An alarm arriving at tick t can be released at tick t. Empty input -> []."""


def _key(a):
    # smallest tuple = most urgent
    return (-a["priority"], a["tick"], a["alarm_id"])


def add_alarm(incidents, priority, tick=0):
    """Campaign rule: Day 2 adds priority 9, Day 5 adds priority 10, at tick 0."""
    new_id = max((a["alarm_id"] for a in incidents), default=0) + 1
    return list(incidents) + [{"alarm_id": new_id, "tick": tick, "priority": priority}]


class MaxHeap:
    """Binary heap of urgency keys. comparisons / moves are counted."""

    def __init__(self):
        self.a = []
        self.comparisons = 0
        self.moves = 0

    def __len__(self):
        return len(self.a)

    def push(self, item):
        self.a.append(item)
        i = len(self.a) - 1
        while i > 0:
            parent = (i - 1) // 2
            self.comparisons += 1
            if self.a[i] < self.a[parent]:
                self.a[i], self.a[parent] = self.a[parent], self.a[i]
                self.moves += 2
                i = parent
            else:
                break

    def pop(self):
        if not self.a:
            raise IndexError("pop from empty queue")
        top = self.a[0]
        last = self.a.pop()
        if self.a:
            self.a[0] = last
            self.moves += 1
            i, n = 0, len(self.a)
            while True:
                l, r, s = 2 * i + 1, 2 * i + 2, i
                if l < n:
                    self.comparisons += 1
                    if self.a[l] < self.a[s]:
                        s = l
                if r < n:
                    self.comparisons += 1
                    if self.a[r] < self.a[s]:
                        s = r
                if s == i:
                    break
                self.a[i], self.a[s] = self.a[s], self.a[i]
                self.moves += 2
                i = s
        return top


def _check(incidents):
    for a in incidents:
        if a["tick"] < 0 or not (1 <= a["priority"] <= 10):
            raise ValueError(f"invalid alarm {a['alarm_id']}: {a}")


def process_heap(incidents, stats=None):
    """Returns [(tick_released, alarm_id), ...]. Time O(n log n)."""
    _check(incidents)
    arrivals = sorted(incidents, key=lambda x: (x["tick"], x["alarm_id"]))
    heap, out, i, n = MaxHeap(), [], 0, len(arrivals)
    t = arrivals[0]["tick"] if n else 0
    while i < n or len(heap):
        if not len(heap) and arrivals[i]["tick"] > t:
            t = arrivals[i]["tick"]            # idle: jump to next arrival
        while i < n and arrivals[i]["tick"] <= t:
            heap.push(_key(arrivals[i]))
            i += 1
        out.append((t, heap.pop()[2]))
        t += 1
    if stats is not None:
        stats["comparisons"], stats["moves"] = heap.comparisons, heap.moves
    return out


def process_scan(incidents, stats=None):
    """Baseline: repeated maximum scan, O(n) per release."""
    _check(incidents)
    arrivals = sorted(incidents, key=lambda x: (x["tick"], x["alarm_id"]))
    pending, out, i, n, comps = [], [], 0, len(arrivals), 0
    t = arrivals[0]["tick"] if n else 0
    while i < n or pending:
        if not pending and arrivals[i]["tick"] > t:
            t = arrivals[i]["tick"]
        while i < n and arrivals[i]["tick"] <= t:
            pending.append(_key(arrivals[i]))
            i += 1
        best = 0
        for j in range(1, len(pending)):
            comps += 1
            if pending[j] < pending[best]:
                best = j
        out.append((t, pending.pop(best)[2]))
        t += 1
    if stats is not None:
        stats["comparisons"] = comps
    return out
