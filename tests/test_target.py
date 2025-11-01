from typing import override
from unittest import TestCase

from wallstreet.domain.target import Target
from wallstreet.domain.errors import SanitizationError
from wallstreet.domain.stock_option import StockOption


class TestTarget(TestCase):
    @override
    def setUp(self) -> None:
        self.META = StockOption(
            name="META",
            price=128.56,
        )
        return super().setUp()

    def test_happy_path(self):
        """Asserts that a target can be created"""
        target = Target(
            option=self.META,
            weight=56.78,
        )
        self.assertEqual(target.option, self.META)
        self.assertEqual(target.weight, 56.78)
        self.assertEqual(
            str(target),
            "Target(option=StockOption(name=META, price=128.56), weight=56.78)",
        )

    def test_weight_sanitization(self):
        """Asserts that the weight is correctly normalized and sanitized"""
        cases = [
            (12.2, 12.20),
            (0.566, 0.57),
            (1, 1.0),
        ]
        for case, result in cases:
            with self.subTest(value=case):
                target = Target(option=self.META, weight=case)
                self.assertEqual(target.weight, result)

        invalid_cases = [
            "1.0",
            False,
            None,
            [],
        ]
        for case in invalid_cases:
            with self.subTest(value=case):
                with self.assertRaises(SanitizationError) as err:
                    Target(option=self.META, weight=case)
                msg = str(err.exception)
                self.assertEqual(msg, "Target weight must be numeric value")

        invalid_cases = [
            (-10, "Target weight cannot be less than zero"),
            (101, "Target weight cannot be more than 100%"),
        ]
        for case, result in invalid_cases:
            with self.subTest(value=case):
                with self.assertRaises(SanitizationError) as err:
                    Target(option=self.META, weight=case)
                msg = str(err.exception)
                self.assertEqual(msg, result)
