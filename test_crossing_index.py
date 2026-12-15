import itertools
import random
import unittest
from crossing_index import CrossingIndex, Hit


def reference(edges, scores, source, high, low, steps):
    state = source
    path = []
    for t in range(1, steps + 1):
        state = edges[state]
        path.append(Hit(t, state))
    up = [hit for hit in path if scores[hit.state] >= high]
    down = [hit for hit in path if scores[hit.state] < low]
    both = next(((a, b) for a in up for b in down if a.step < b.step), None)
    return next(iter(up), None), next(iter(down), None), both


class TestIndex(unittest.TestCase):
    def check(self, index, edges, scores, source, high, low, steps):
        self.assertEqual((
            index.first_at_least(source, high, steps),
            index.first_below(source, low, steps),
            index.ordered_crossing(source, high, low, steps),
        ), reference(edges, scores, source, high, low, steps))

    def test_all_tiny_graphs(self):
        n = 3
        count = 0
        for edges in itertools.product(range(n), repeat=n):
            for scores in itertools.product((-1, 1), repeat=n):
                idx = CrossingIndex(edges, scores, 7)
                for source, high, low, steps in itertools.product(
                        range(n), (-1, 0, 2), (-1, 0, 2), range(8)):
                    self.check(idx, edges, scores, source, high, low, steps)
                    count += 1
        self.assertEqual(count, 46656)

    def test_random(self):
        rng = random.Random(9026)
        for _ in range(100):
            n = rng.randrange(1, 51)
            edges = [rng.randrange(n) for _ in range(n)]
            scores = [rng.randint(-20, 20) for _ in range(n)]
            limit = rng.randrange(51)
            idx = CrossingIndex(iter(edges), iter(scores), limit)
            for _ in range(20):
                self.check(idx, edges, scores, rng.randrange(n),
                           rng.randint(-24, 24), rng.randint(-24, 24), rng.randint(0, limit))

    def test_huge_limit(self):
        limit = 10**100
        idx = CrossingIndex([1, 2, 1], [10, -3, 8], limit)
        self.assertIsNone(idx.first_at_least(0, 9))
        self.assertIsNone(idx.first_below(0, -3))
        self.assertEqual(idx.ordered_crossing(0, 8, -2), (Hit(2, 2), Hit(3, 1)))
        self.assertIsNone(idx.ordered_crossing(0, 8, -2, 2))

    def test_step_zero_and_overlapping_thresholds(self):
        self.assertIsNone(CrossingIndex([0], [7], 0).first_below(0, 8))
        idx = CrossingIndex([0], [7], 2)
        self.assertEqual(idx.ordered_crossing(0, 7, 8), (Hit(1, 0), Hit(2, 0)))
        self.assertIsNone(idx.ordered_crossing(0, 7, 8, 1))
        self.assertIsNone(idx.first_below(0, 7))

    def test_bad_inputs(self):
        for args in [([], [], 0), ([1], [1], 4), ([0], [], 4), ([0], [1], -1)]:
            with self.assertRaises(ValueError):
                CrossingIndex(*args)
        idx = CrossingIndex([0], [7], 2)
        for args in [(2, 0, 0), (0, 0, -1), (0, 0, 3)]:
            with self.assertRaises(ValueError):
                idx.first_at_least(*args)
        for args in [(False, 0, 0), (0, 1.5, 1), (0, 0, 1.5)]:
            with self.assertRaises(TypeError):
                idx.first_below(*args)


if __name__ == "__main__":
    unittest.main()
