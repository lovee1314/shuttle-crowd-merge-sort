"""Run with: python -m unittest discover -s tests -v"""

import unittest
import random

from app import EXAMPLE, load, merge_sort_with_trace, move, parse_stops, render_frame


class ShuttleRankingTests(unittest.TestCase):
    def test_example_ranks_busiest_first_and_preserves_ties(self):
        ranking, frames = merge_sort_with_trace(parse_stops(EXAMPLE))
        self.assertEqual([stop["name"] for stop in ranking], [
            "Student Centre", "Gym", "Union Street", "Library", "Residence", "West Campus"
        ])
        self.assertEqual(frames[-1]["action"], "Result")
        self.assertTrue(any(frame["action"] == "Compare" for frame in frames))

    def test_empty_algorithm_input(self):
        ranking, frames = merge_sort_with_trace([])
        self.assertEqual(ranking, [])
        self.assertEqual(frames[-1]["action"], "Result")

    def test_one_stop_and_zero_count(self):
        ranking, _ = merge_sort_with_trace(parse_stops("Only stop, 0"))
        self.assertEqual([(item["name"], item["count"]) for item in ranking], [("Only stop", 0)])

    def test_already_ranked_and_reverse_ranked(self):
        for text in ("A, 9\nB, 5\nC, 1", "C, 1\nB, 5\nA, 9"):
            ranking, _ = merge_sort_with_trace(parse_stops(text))
            self.assertEqual([stop["count"] for stop in ranking], [9, 5, 1])

    def test_equal_counts_stay_in_original_order(self):
        ranking, _ = merge_sort_with_trace(parse_stops("A, 4\nB, 4\nC, 4"))
        self.assertEqual([stop["name"] for stop in ranking], ["A", "B", "C"])

    def test_many_small_lists_match_a_reference_sort(self):
        generator = random.Random(121)
        for length in range(13):
            for _ in range(20):
                stops = [
                    {"name": f"Stop {index}", "count": generator.randrange(6), "order": index}
                    for index in range(length)
                ]
                ranking, _ = merge_sort_with_trace(stops)
                # A built-in sort is used only as an independent test oracle.
                expected = sorted(stops, key=lambda stop: -stop["count"])
                self.assertEqual(ranking, expected)

    def test_quoted_comma_and_html_are_safe(self):
        ranking, frames = merge_sort_with_trace(parse_stops('"North, Gate", 8\n<script>, 2'))
        self.assertEqual(ranking[0]["name"], "North, Gate")
        self.assertNotIn("<script>", render_frame(frames[-1], len(frames) - 1, len(frames)))

    def test_bad_inputs_show_helpful_errors(self):
        cases = ("", "Stop", "Stop, -1", "Stop, 1.5", "Stop, 10000", "Stop, " + "1" * 5000, "A, 1\na, 2", "A, 1, 2")
        for text in cases:
            with self.subTest(text=text):
                state, _, _, _, error = load(text)
                self.assertEqual(state, {})
                self.assertIn("Please fix the input", error)

    def test_too_many_stops(self):
        with self.assertRaisesRegex(ValueError, "at most 12"):
            parse_stops("\n".join(f"Stop {i}, {i}" for i in range(13)))

    def test_step_navigation_stays_in_range(self):
        state, _, _, _, error = load("A, 1\nB, 2")
        self.assertEqual(error, "")
        state, _, _, counter = move(state, -1)
        self.assertEqual(counter, "Step 1 / " + str(len(state["frames"])))
        for _ in range(50):
            state, _, _, counter = move(state, 1)
        self.assertEqual(state["position"], len(state["frames"]) - 1)


if __name__ == "__main__":
    unittest.main()
