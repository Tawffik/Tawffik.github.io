#!/usr/bin/env python3
"""The verdict rule, tested without a network.

Each case is a pair of distributions and the answer the rule must give. The
third case is the one that matters: overlapping samples at a small n must come
back NOT-MEASURED, not NOT-PROVEN, because the sample cannot separate the two
worlds at the effect size asked about.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rig  # noqa: E402


class VerdictRule(unittest.TestCase):
    def test_separated_samples_prove(self):
        a = [10.0] * 30
        b = [210.0] * 30
        lo, hi = rig.median_ci(a, b)
        self.assertEqual(rig.verdict(lo, hi, 200.0), 'PROVEN')

    def test_identical_samples_are_not_proven(self):
        a = [10.0, 12.0, 11.0, 9.0, 13.0] * 6
        b = [10.0, 12.0, 11.0, 9.0, 13.0] * 6
        lo, hi = rig.median_ci(a, b)
        self.assertEqual(rig.verdict(lo, hi, 200.0), 'NOT-PROVEN')

    def test_noisy_small_sample_is_not_measured(self):
        a = [5.0, 400.0, 8.0]
        b = [9.0, 380.0, 12.0]
        lo, hi = rig.median_ci(a, b)
        self.assertEqual(rig.verdict(lo, hi, 200.0), 'NOT-MEASURED')

    def test_ci_is_deterministic_for_a_seed(self):
        a = [1.0, 2.0, 3.0, 4.0]
        b = [2.0, 3.0, 4.0, 5.0]
        self.assertEqual(rig.median_ci(a, b), rig.median_ci(a, b))

    def test_zero_effect_boundary_is_not_proven(self):
        # a CI that includes 0 but sits well inside the effect size
        self.assertEqual(rig.verdict(-5.0, 5.0, 200.0), 'NOT-PROVEN')
        # a CI that includes 0 and is wider than the effect size
        self.assertEqual(rig.verdict(-250.0, 150.0, 200.0), "NOT-MEASURED")


if __name__ == '__main__':
    unittest.main(verbosity=2)
