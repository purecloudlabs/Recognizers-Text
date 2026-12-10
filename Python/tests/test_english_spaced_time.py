"""Tests for English times written without a colon, as speech-to-text often returns them (e.g. "2 30")."""

import unittest

from recognizers_suite import Culture, recognize_datetime


class TestEnglishSpacedTime(unittest.TestCase):
    """English `H MM` times resolve to the full time, not just the hour."""

    CASES = [
        ("2 30", ["02:30:00", "14:30:00"]),
        ("2 15", ["02:15:00", "14:15:00"]),
        ("2 45", ["02:45:00", "14:45:00"]),
        ("12 00", ["12:00:00", "00:00:00"]),
        ("14 30", ["14:30:00"]),
        ("2 30.", ["02:30:00", "14:30:00"]),
        ("at 2 30", ["02:30:00", "14:30:00"]),
        ("2 30 pm", ["14:30:00"]),
        ("2 30 am", ["02:30:00"]),
        ("2 15 pm", ["14:15:00"]),
        ("2 45 p.m.", ["14:45:00"]),
        # Forms that already worked and must not change
        ("2:30", ["02:30:00", "14:30:00"]),
        ("2:15 pm", ["14:15:00"]),
        ("2 pm", ["14:00:00"]),
    ]

    NO_TIME = [
        "2 60",
        "2 5",
        "I have 2 30 apples",
        "table 2 30 people",
        "2 30 3 45",
    ]

    def test_spaced_time_resolves_minutes(self):
        """Each utterance resolves to its expected time values."""
        for text, expected in self.CASES:
            with self.subTest(text=text):
                results = recognize_datetime(text, Culture.English)
                self.assertEqual(1, len(results))
                self.assertEqual(expected, [v["value"] for v in results[0].resolution["values"]])

    def test_spaced_numbers_in_other_contexts_are_not_times(self):
        """Number pairs that are not a standalone time produce no time entity."""
        for text in self.NO_TIME:
            with self.subTest(text=text):
                self.assertEqual([], recognize_datetime(text, Culture.English))

    def test_spaced_time_with_date(self):
        """A spaced time with am/pm combines with a following date word."""
        results = recognize_datetime("3 30 pm tomorrow", Culture.English)
        self.assertEqual(1, len(results))
        self.assertTrue(results[0].resolution["values"][0]["value"].endswith("15:30:00"))
