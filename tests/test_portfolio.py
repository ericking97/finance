from typing import override
from unittest import TestCase

from wallstreet.domain.errors import SanitizationError
from wallstreet.domain.portfolio import Portfolio
from wallstreet.domain.stock import Stock
from wallstreet.domain.stock_option import StockOption
from wallstreet.domain.target import Target


class TestPortfolio(TestCase):
    @override
    def setUp(self) -> None:
        self.META = StockOption(name="META", price=128.56)
        self.APPL = StockOption(name="APPL", price=150.8)
        self.AMZN = StockOption(name="AMZN", price=13.33)
        self.StockMETA = Stock(qty=10, option=self.META)
        self.StockAPPL = Stock(qty=3, option=self.APPL)
        self.TargetMETA = Target(option=self.META, weight=73.80)
        self.TargetAPPL = Target(option=self.APPL, weight=26.2)
        self.PF = Portfolio(
            stocks=[self.StockMETA, self.StockAPPL],
            targets=[self.TargetMETA, self.TargetAPPL],
        )
        return super().setUp()

    def test_empty_portfolio_initial_values(self):
        """Tests that an empty portfolio behaves correctly"""
        p = Portfolio(stocks=[], targets=[])
        self.assertEqual(p.stocks, [])
        self.assertEqual(p.stock_map, {})
        self.assertEqual(p.targets, [])
        self.assertEqual(p.target_map, {})
        self.assertEqual(p.allocated(), {})
        self.assertEqual(p.target_distribution(), {})
        self.assertEqual(p.total(), 0)
        self.assertEqual(p.balance(), 0)
        self.assertEqual(p.is_balanced(), True)

    def test_portfolio_buy(self):
        """Tests that the portfolio can buy stocks correctly"""
        p = Portfolio(stocks=[], targets=[])
        p.buy(option=self.META, qty=2)
        self.assertEqual(len(p.stocks), 1)
        self.assertEqual(
            p.allocated(),
            {
                "META": 100.0,
            },
        )
        self.assertEqual(p.balance(), 257.12)
        p.buy(option=self.APPL, qty=10)
        self.assertEqual(len(p.stocks), 2)
        self.assertEqual(p.balance(), 1765.12)
        self.assertEqual(
            p.allocated(),
            {
                "META": 14.57,
                "APPL": 85.43,
            },
        )
        p.buy(option=self.META, qty=8)
        self.assertEqual(p.stock_map["META"].qty, 10)

        cases = [
            (False, "Quantity to buy must be numeric"),
            (None, "Quantity to buy must be numeric"),
            ([], "Quantity to buy must be numeric"),
            (-10, "Cannot buy negative or zero stocks"),
            (0, "Cannot buy negative or zero stocks"),
        ]
        for case, result in cases:
            with self.subTest(value=case):
                with self.assertRaises(SanitizationError) as err:
                    p.buy(option=self.META, qty=case)
                msg = str(err.exception)
                self.assertEqual(msg, result)

    def test_portfolio_happy_path(self):
        """Asserts that the portfolio metadata matches what's expected"""
        self.assertEqual(
            self.PF.stock_map,
            {
                "META": self.StockMETA,
                "APPL": self.StockAPPL,
            },
        )
        self.assertEqual(
            self.PF.target_distribution(),
            {
                "META": self.TargetMETA.weight,
                "APPL": self.TargetAPPL.weight,
            },
        )
        self.assertEqual(self.PF.total(), 13)
        self.assertEqual(self.PF.balance(), 1738)
        self.assertEqual(
            self.PF.allocated(),
            {
                "META": 73.97,
                "APPL": 26.03,
            },
        )
        self.assertTrue(self.PF.is_balanced())

    def test_targets_sanitization(self):
        """Validates that the targets are sanitized"""
        with self.assertRaises(SanitizationError) as err:
            self.PF.targets = [
                Target(option=self.META, weight=30),
                Target(option=self.APPL, weight=30),
            ]
        msg = str(err.exception)
        self.assertEqual(msg, "Targets must sum 100%")

    def test_unbalanced_portfolio(self):
        """Asserts that the portfolio is unbalanced correctly"""
        self.PF.stock_map["META"].qty = 100
        self.assertFalse(self.PF.is_balanced())

    def test_rebalance(self):
        """Asserts that the rebalance method gives us correct
        instructions to balance our portfolio"""
        self.PF.stock_map["META"].qty = 68
        self.PF.stock_map["APPL"].qty = 27
        self.PF.targets = [
            Target(option=self.AMZN, weight=31.4),
            Target(option=self.APPL, weight=28.5),
            Target(option=self.META, weight=40.1),
        ]

        self.assertEqual(self.PF.balance(), 12813.68)
        self.assertEqual(
            self.PF.allocated(),
            {
                "META": 68.22,
                "APPL": 31.78,
            },
        )
        self.assertEqual(
            self.PF.target_distribution(),
            {
                "AMZN": 31.4,
                "META": 40.1,
                "APPL": 28.5,
            },
        )
        self.assertFalse(self.PF.is_balanced())
        port = self.PF.rebalanced()
        self.assertTrue(port.is_balanced())
