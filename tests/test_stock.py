from typing import override
from unittest import TestCase

from wallstreet.domain.errors import SanitizationError
from wallstreet.domain.stock import Stock
from wallstreet.domain.stock_option import StockOption


class TestStock(TestCase):
    @override
    def setUp(self) -> None:
        self.META = StockOption(
            name="META",
            price=128.56,
        )
        return super().setUp()

    def test_happy_path(self):
        """Asserts the normal behaviour for the stock class"""
        stock = Stock(
            qty=10,
            option=self.META,
        )
        self.assertEqual(stock.qty, 10)
        self.assertEqual(stock.option, self.META)
        self.assertEqual(stock.balance(), round(10 * self.META.price, 2))

    def test_qty_sanitization(self):
        """Tests that the quantity is being sanitized and normalized
        based on business rules.
        """
        NUMERIC = "Quantity must be numeric"
        GTZERO = "Quantity must be greater than zero"
        cases = [
            (False, NUMERIC),
            (None, NUMERIC),
            ([], NUMERIC),
            (-10, GTZERO),
            (0, GTZERO),
        ]
        for case, result in cases:
            with self.subTest(value=case):
                with self.assertRaises(SanitizationError) as err:
                    Stock(
                        qty=case,
                        option=self.META,
                    )
                msg = str(err.exception)
                self.assertEqual(msg, result)

    def test_balance(self):
        """Asserts that the balance method is working as expected"""
        stock = Stock(qty=10, option=self.META)
        self.assertEqual(stock.balance(), 1285.6)
        stock.qty = 5
        self.assertEqual(stock.balance(), 642.8)
        stock.qty = 7
        self.assertEqual(stock.balance(), 899.92)
