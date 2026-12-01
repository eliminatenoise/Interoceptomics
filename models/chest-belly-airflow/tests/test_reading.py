"""Tests of reading a recording (section 8) on invented text only."""

import math
import unittest

import numpy as np

from pipeline import constants as k
from pipeline import reading as rd
from tests.invented import invented_counts, to_text


class ReadingTests(unittest.TestCase):
    def test_header_cut_and_row1(self):
        cols = invented_counts(rows=300)
        rec = rd.parse_text(to_text(cols, header=True, unfilled=50))
        self.assertTrue(rec.header)
        self.assertEqual(rec.T, 300)
        self.assertEqual(rec.rows_in_file, 350)
        self.assertEqual((rec.chest_depth, rec.chest_width), (20.0, 28.0))
        np.testing.assert_array_equal(rec.gauge, cols[:, 1])

    def test_no_header(self):
        rec = rd.parse_text(to_text(invented_counts(rows=50), header=False))
        self.assertFalse(rec.header)
        self.assertEqual(rec.T, 50)

    def test_cut_is_before_first_negative_time_stamp(self):
        cols = invented_counts(rows=100)
        cols[60, 0] = -1.487
        rec = rd.recording_from_columns(cols)
        self.assertEqual(rec.T, 60)

    def test_unreadable_later_line(self):
        text = to_text(invented_counts(rows=20)).split("\n")
        text[5] = "0.05,7938,abc,8183,22126,19049,0,0"
        with self.assertRaises(rd.UnreadableFile):
            rd.parse_text("\n".join(text))
        text[5] = "0.05,7938,nan,8183,22126,19049,0,0"
        with self.assertRaises(rd.UnreadableFile):
            rd.parse_text("\n".join(text))
        text[5] = "0.05,7938,8200,8183"
        with self.assertRaises(rd.UnreadableFile):
            rd.parse_text("\n".join(text))

    def test_fields_after_the_sixth_are_not_checked(self):
        text = to_text(invented_counts(rows=20)).split("\n")
        text[5] = text[5].rsplit(",", 2)[0] + ",x,y"
        self.assertEqual(rd.parse_text("\n".join(text)).T, 20)

    def test_first_row_negative_is_unreadable(self):
        cols = invented_counts(rows=10)
        cols[0, 0] = -1.0
        with self.assertRaises(rd.UnreadableFile):
            rd.recording_from_columns(cols)

    def test_rate(self):
        t = np.arange(101) * 0.01
        self.assertAlmostEqual(rd.rate(t), 100.0)
        self.assertAlmostEqual(rd.row_period(np.arange(7000) * 0.0125), 0.0125)

    def test_pressure_constant(self):
        self.assertAlmostEqual(float(rd.pressure_cmh2o(8192)), 0.0)
        self.assertAlmostEqual(float(rd.pressure_cmh2o(8192 + 254)), 254 * 0.010727990391484985)
        a, b = rd.limb_drops(np.array([8178.02]), np.array([8186.03]))
        self.assertAlmostEqual(float(a[0]), 0.0, places=3)
        self.assertAlmostEqual(float(b[0]), 0.0, places=3)

    def test_flow_sign_and_size(self):
        # inspiratory drop larger than expiratory: D < 0, breathing in, positive flow
        f = rd.flow_from_drops(np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]))
        self.assertAlmostEqual(f[0], k.K_FLOW)
        self.assertAlmostEqual(f[1], -k.K_FLOW)
        self.assertEqual(f[2], 0.0)
        one = rd.flow_from_drops(np.array([k.CMH2O_PER_COUNT]), np.array([0.0]))[0]
        self.assertAlmostEqual(one, 0.1115, places=3)

    def test_tape_formulas(self):
        counts = np.array([0.0, 4096.0, 22126.0])
        spiral = rd.tape_mm(counts)
        self.assertAlmostEqual(spiral[0], 108.0)
        self.assertAlmostEqual(spiral[1], 108 + 2 * math.pi * (22 - 0.075))
        authors = rd.tape_mm_authors(counts)
        t = 22126 / 4096
        self.assertAlmostEqual(authors[2], 108 + 2 * math.pi * (22 - 0.15 * 5) * t)
        # one count is about 0.034 mm
        self.assertAlmostEqual(float(np.diff(rd.tape_mm(np.array([20000.0, 20001.0])))[0]), 0.034, places=2)

    def test_unit_check(self):
        cols = invented_counts(rows=400)
        counts = rd.recording_from_columns(cols)
        units_cols = cols.copy()
        units_cols[:, 1:4] = rd.pressure_cmh2o(cols[:, 1:4])
        units_cols[:, 4] = rd.tape_mm_authors(cols[:, 4])
        units_cols[:, 5] = rd.tape_mm_authors(cols[:, 5])
        units = rd.recording_from_columns(units_cols)
        result = rd.unit_check(counts, units)
        self.assertTrue(result["passed"])
        self.assertEqual(result["pressure_share"], 1.0)
        units_cols[:10, 2] += 0.01
        bad = rd.unit_check(counts, rd.recording_from_columns(units_cols))
        self.assertFalse(bad["passed"])


if __name__ == "__main__":
    unittest.main()
