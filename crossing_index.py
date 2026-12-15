"""Binary-lifting queries for threshold crossings on deterministic state graphs."""
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True, slots=True)
class Hit:
    step: int
    state: int


def _int(arg: int, label: str) -> int:
    if type(arg) is not int:
        raise TypeError(f"{label} must be an integer")
    return arg


class CrossingIndex:
    """Index a deterministic graph. The start is at time zero and is not tested."""

    __slots__ = ("_size", "_limit", "_jump", "_lo", "_hi")

    def __init__(self, successors: Iterable[int], values: Iterable[int], limit: int):
        """successors[i] is the state one step after i, with score values[i]."""
        nxt, score = tuple(successors), tuple(values)
        self._size = len(nxt)
        if not nxt or len(score) != len(nxt):
            raise ValueError("provide one successor and one score per state")
        for state in nxt:
            self._state(state)
        for value in score:
            _int(value, "score")
        if _int(limit, "limit") < 0:
            raise ValueError("limit cannot be negative")
        self._limit = limit
        self._jump, self._lo, self._hi = [], [], []
        low = high = tuple(score[v] for v in nxt)
        for power in range(limit.bit_length()):
            if power:
                low = tuple(min(a, low[v]) for a, v in zip(low, nxt))
                high = tuple(max(a, high[v]) for a, v in zip(high, nxt))
                nxt = tuple(nxt[v] for v in nxt)
            self._jump.append(nxt)
            self._lo.append(low)
            self._hi.append(high)

    def _state(self, state):
        if not 0 <= _int(state, "state") < self._size:
            raise ValueError("state out of range")

    def _budget(self, steps):
        if steps is None:
            return self._limit
        if not 0 <= _int(steps, "steps") <= self._limit:
            raise ValueError("steps must be between zero and the index limit")
        return steps

    def _first(self, state, threshold, steps, at_least):
        self._state(state)
        _int(threshold, "threshold")
        budget = self._budget(steps)
        elapsed = 0
        extrema = self._hi if at_least else self._lo
        for power in range(budget.bit_length() - 1, -1, -1):
            length = 1 << power
            if elapsed + length > budget:
                continue
            test = extrema[power][state] >= threshold
            if test != at_least:
                state = self._jump[power][state]
                elapsed += length
        if elapsed == budget:
            return None
        return Hit(elapsed + 1, self._jump[0][state])

    def first_at_least(self, start: int, threshold: int, steps: int | None = None) -> Hit | None:
        """Earliest score >= threshold among the next steps transitions."""
        return self._first(start, threshold, steps, True)

    def first_below(self, start: int, threshold: int, steps: int | None = None) -> Hit | None:
        """Earliest score < threshold among the next steps transitions."""
        return self._first(start, threshold, steps, False)

    def ordered_crossing(
        self, start: int, high: int, low: int, steps: int | None = None
    ) -> tuple[Hit, Hit] | None:
        """First score >= high, then first strictly later score < low within steps."""
        _int(low, "low")
        budget = self._budget(steps)
        first = self.first_at_least(start, high, budget)
        if first is None:
            return None
        second = self.first_below(first.state, low, budget - first.step)
        if second is None:
            return None
        return first, Hit(first.step + second.step, second.state)
