import math
import unittest

from src.trapezoidal import (
    exact_integral,
    partition_indices,
    trapezoidal_parallel,
    trapezoidal_serial,
)
from src.race_condition_demo import trapezoidal_parallel_buggy


class TrapezoidalRuleTests(unittest.TestCase):
    def test_exact_integral_for_project_interval(self):
        self.assertAlmostEqual(exact_integral(0.0, math.pi), 2.0, places=14)

    def test_serial_accuracy_improves_with_more_intervals(self):
        coarse_error = abs(trapezoidal_serial(0.0, math.pi, 100) - 2.0)
        fine_error = abs(trapezoidal_serial(0.0, math.pi, 10_000) - 2.0)
        self.assertLess(fine_error, coarse_error)

    def test_parallel_matches_serial(self):
        expected = trapezoidal_serial(0.0, math.pi, 20_000)
        for workers in (1, 2, 4, 8):
            actual = trapezoidal_parallel(0.0, math.pi, 20_000, workers)
            self.assertAlmostEqual(actual, expected, places=12)

    def test_partition_covers_each_interior_index_once(self):
        n, workers = 1_003, 8
        chunks = partition_indices(n, workers)
        indices = [
            index
            for start, end in chunks
            for index in range(start, end)
        ]
        self.assertEqual(indices, list(range(1, n)))
        lengths = [end - start for start, end in chunks]
        self.assertLessEqual(max(lengths) - min(lengths), 1)

    def test_partition_handles_more_workers_than_points(self):
        self.assertEqual(partition_indices(3, 10), [(1, 2), (2, 3)])

    def test_invalid_interval_count_is_rejected(self):
        for n in (0, -1, 1.5, True):
            with self.subTest(n=n):
                with self.assertRaises(ValueError):
                    trapezoidal_serial(0.0, math.pi, n)

    def test_invalid_thread_count_is_rejected(self):
        for workers in (0, -2, 1.5, True):
            with self.subTest(workers=workers):
                with self.assertRaises(ValueError):
                    trapezoidal_parallel(0.0, math.pi, 100, workers)

    def test_invalid_bounds_are_rejected(self):
        with self.assertRaises(ValueError):
            trapezoidal_serial(2.0, 1.0, 100)

    def test_buggy_demo_exposes_lost_updates(self):
        incorrect = trapezoidal_parallel_buggy(0.0, math.pi, 4_000, 4)
        self.assertGreater(abs(incorrect - 2.0), 0.5)


if __name__ == "__main__":
    unittest.main()
