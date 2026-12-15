# Crossing index

Query a deterministic state graph for an alarm and a later recovery. Each
state has a signed integer score and exactly one successor. The graph can
have cycles, self-loops and merging paths. A query can start at any state,
choose its own thresholds, and use any transition budget up to the
preprocessed limit.

For example, the graph below goes from idle to warm, hot, then back to
warm. Find the first alarm at 80 or higher and the first subsequent
reading below 60.

```python
>>> from crossing_index import CrossingIndex
>>> idx = CrossingIndex([1, 2, 1], [20, 50, 85], limit=10**12)
>>> idx.ordered_crossing(0, high=80, low=60)
(Hit(step=2, state=2), Hit(step=3, state=1))
>>> idx.first_at_least(0, 50)
Hit(step=1, state=1)
>>> idx.first_below(0, 30) is None
True
>>> idx.ordered_crossing(0, high=80, low=60, steps=2) is None
True

```

Only transitions 1 through the chosen budget count. The initial score
is excluded. The upper comparison is inclusive, the lower one strict.
Even if both tests could pass on the same reading, the recovery must
be strictly later. Both reported step numbers refer to the original
start, not the time since the alarm.

## Method

For each state and power of two up to the limit, the index stores the
destination and the minimum and maximum score over the next block of
that many transitions. Compose adjacent blocks to double their lengths.
A first-hit query greedily skips the longest available event-free blocks,
trying powers in descending order. This constructs the binary expansion
of the longest event-free prefix. The very next transition, if within
budget, must be a hit. The earliest alarm leaves all possible later
recoveries available, so two such queries suffice for an ordered crossing.

For n states and limit L, preprocessing takes O(n log(2+L)) time and
space. Queries take O(log(2+L)) time and O(1) extra words, counting
integer operations as unit cost. Very large scores or budgets also incur
the usual bit-complexity costs.

Python 3.10+, no dependencies. Run `python -B -m unittest -q` and
`python -B -m doctest README.md`. Tests include 46,656 exhaustive tiny
cases, 2,000 randomized comparisons to direct simulation, and an index
with a 100-digit-scale budget.

MIT license.
