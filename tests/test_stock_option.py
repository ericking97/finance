from unittest import TestCase

from wallstreet.domain.stock_option import StockOption
from wallstreet.domain.errors import SanitizationError


class TestStockOption(TestCase):
    def test_happy_path(self):
        """Asserts that a stock can be created"""
        stock = StockOption(
            name="META",
            price=128.5,
        )
        self.assertEqual(stock.name, "META")
        self.assertEqual(stock.price, 128.5)
        self.assertEqual(str(stock), "StockOption(name=META, price=128.5)")

    def test_name_sanitization(self):
        """Asserts that the sanitization process for the name correctly
        check the business rules
        """
        cases = [
            ("  META", "META"),
            ("IBMS  ", "IBMS"),
            (" GOOL ", "GOOL"),
            (" amaz ", "AMAZ"),
        ]
        for case, result in cases:
            with self.subTest(value=case):
                stock = StockOption(
                    name=case,
                    price=10,
                )
                self.assertEqual(stock.name, result)

        invalid_cases = [
            1.0,
            False,
            None,
            [],
        ]
        for case in invalid_cases:
            with self.subTest(value=case):
                with self.assertRaises(SanitizationError) as err:
                    StockOption(case, 10.0)
                msg = str(err.exception)
                self.assertEqual(msg, "Name must be string")

        invalid_cases = [
            "MT",
            "MT  ",
            "GOOGLE",
        ]
        for case in invalid_cases:
            with self.subTest(value=case):
                with self.assertRaises(SanitizationError) as err:
                    StockOption(case, 10.0)
                msg = str(err.exception)
                self.assertEqual(msg, "Name must be 4 characters")

    def test_price_sanitization(self):
        """Asserts that the price sanitization works correctly based on
        business rules"""
        cases = [
            (12.2, 12.20),
            (0.566, 0.57),
            (1, 1.0),
        ]
        for case, result in cases:
            with self.subTest(value=case):
                stock = StockOption(
                    name="META",
                    price=case,
                )
                self.assertEqual(stock.price, result)

        invalid_cases = [
            "1.0",
            False,
            None,
            [],
        ]
        for case in invalid_cases:
            with self.subTest(value=case):
                with self.assertRaises(SanitizationError) as err:
                    StockOption(
                        name="Meta",
                        price=case,
                    )
                msg = str(err.exception)
                self.assertEqual(msg, "Price must be numeric")

        invalid_cases = [0.0, -10.0]
        for case in invalid_cases:
            with self.subTest(value=case):
                with self.assertRaises(SanitizationError) as err:
                    StockOption(
                        name="Meta",
                        price=case,
                    )
                msg = str(err.exception)
                self.assertEqual(msg, "Price must be greater than zero")
