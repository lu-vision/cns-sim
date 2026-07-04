#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import unittest

from utils.gcode_parser import GCodeParser
from core.b_compensation import calculate_b_compensation
from core.c_compensation import calculate_c_compensation


class ToolpathContinuityTests(unittest.TestCase):
    def test_parser_skips_duplicate_start_point(self):
        parser = GCodeParser()
        parser.parse(
            """
            G01 X0 Y0
            G01 X100 Y0
            G01 X100 Y50
            G01 X0 Y50
            G01 X0 Y0
            """
        )

        self.assertEqual(
            parser.get_toolpath(),
            [(0, 0), (100.0, 0.0), (100.0, 50.0), (0.0, 50.0), (0.0, 0.0)],
        )

    def test_c_compensation_closed_rectangle_starts_at_corner_intersection(self):
        points = [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]

        result, warnings = calculate_c_compensation(points, 5.0, "G41")

        self.assertEqual(warnings, [])
        self.assertEqual(len(result), 5)
        self.assertAlmostEqual(result[0][0], 5.0)
        self.assertAlmostEqual(result[0][1], 5.0)
        self.assertEqual(result[0], result[-1])

    def test_b_compensation_closed_rectangle_keeps_last_offset_segment(self):
        points = [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]

        result, warnings = calculate_b_compensation(points, 5.0, "G41")

        self.assertEqual(warnings, [])
        self.assertIn((5.0, 0.0), result)
        idx = result.index((5.0, 0.0))
        self.assertGreater(idx, 0)
        self.assertAlmostEqual(result[idx - 1][0], 5.0)
        self.assertAlmostEqual(result[idx - 1][1], 50.0)
        self.assertEqual(result[0], result[-1])

    def test_b_compensation_uses_tool_radius_arc_at_every_corner(self):
        points = [(0, 0), (100, 0), (100, -50)]
        radius = 5.0

        result, warnings = calculate_b_compensation(points, radius, "G41")

        self.assertEqual(warnings, [])
        self.assertGreater(len(result), 3)

        corner = (100.0, 0.0)
        corner_arc = result[1:-1]
        for x, y in corner_arc:
            distance = ((x - corner[0]) ** 2 + (y - corner[1]) ** 2) ** 0.5
            self.assertAlmostEqual(distance, radius, places=6)

        self.assertAlmostEqual(result[1][0], 100.0)
        self.assertAlmostEqual(result[1][1], 5.0)
        self.assertAlmostEqual(result[-2][0], 105.0)
        self.assertAlmostEqual(result[-2][1], 0.0)

    def test_b_left_compensation_is_right_compensation_shrunk_by_tool_diameter(self):
        points = [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]
        radius = 5.0
        diameter = radius * 2

        left, left_warnings = calculate_b_compensation(points, radius, "G41")
        right, right_warnings = calculate_b_compensation(points, radius, "G42")

        self.assertEqual(left_warnings, [])
        self.assertEqual(right_warnings, [])
        self.assertEqual(len(left), len(right))

        for left_point, right_point in zip(left, right):
            distance = (
                (left_point[0] - right_point[0]) ** 2
                + (left_point[1] - right_point[1]) ** 2
            ) ** 0.5
            self.assertAlmostEqual(distance, diameter, places=6)


if __name__ == "__main__":
    unittest.main()
