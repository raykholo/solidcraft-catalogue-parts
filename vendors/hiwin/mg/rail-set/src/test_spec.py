"""Focused regressions for MGW coordinate and through-thread spec checks."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
from runtime import registry
from runtime.check import Rows

GEN = registry.find('MGN12H2R300Z0C')
CHECK = GEN.module('check')
CATALOGUE = GEN.module('catalogue')


class SpecTests(unittest.TestCase):
    def positions_pass(self, expected, measured):
        rows = Rows()
        CHECK._position_rows(rows, 'positions', expected, measured, 'S4')
        return all(row[0] for row in rows.rows)

    def test_coordinate_roundoff_and_tolerance(self):
        self.assertTrue(self.positions_pass([0], [-4.8e-14]))
        self.assertTrue(self.positions_pass([15, 55], [15, 54.999999999999986]))
        self.assertTrue(self.positions_pass([-11.5, 11.5], [-11.50000000000005, 11.499999999999947]))
        self.assertTrue(self.positions_pass([15], [15.004]))
        self.assertFalse(self.positions_pass([15], [15.006]))

    def test_missing_extra_and_displaced_positions_fail(self):
        self.assertFalse(self.positions_pass([15, 55], [15]))
        self.assertFalse(self.positions_pass([15], [15, 55]))
        self.assertFalse(self.positions_pass([-11.5, 11.5], [-11.5, 12]))

    def test_through_threads_end_at_channel_roof(self):
        for code, expected in [('MGW3C1R150M', 1.6), ('MGW3H1R150M', 1.6),
                               ('MGW5CL1R150M-O', 2.5)]:
            with self.subTest(code=code):
                self.assertEqual(CHECK._thread_depth(CATALOGUE.parse(code)), expected)

    def test_blind_thread_depths_remain_catalogue_values(self):
        for code in ['MGW2C1R150M', 'MGW5C1R150M-O', 'MGW12H2R300',
                     'MGN12H2R300Z0C', 'MGN15H1R200Z0C', 'MGN9C1R195ZFH']:
            with self.subTest(code=code):
                part = CATALOGUE.parse(code)
                self.assertEqual(CHECK._thread_depth(part), part.block['M_depth'])


if __name__ == '__main__':
    unittest.main()
