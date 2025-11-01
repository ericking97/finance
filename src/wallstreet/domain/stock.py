from dataclasses import dataclass
from typing import override

from wallstreet.domain.errors import SanitizationError
from wallstreet.domain.stock_option import StockOption
from wallstreet.domain.utils import check_numeric


@dataclass
class Stock:
    _qty: int
    _option: StockOption

    def __init__(self, qty: int, option: StockOption):
        self.qty = qty
        self.option = option

    @override
    def __str__(self) -> str:
        return f"Stock(qty={self.qty}, stock={str(self.option)})"

    @property
    def qty(self) -> int:
        """Returns the qty buyed

        :returns: Quantity
        :rtype: int
        """
        return self._qty

    @qty.setter
    def qty(self, qty: int):
        """Setter for qty, checks that the value passed is numeric and
        greater than zero.

        :param qty: Quantity to buy
        :type qty: int

        :raises SanitizationError: If the quantity is not numeric or
            lesser than zero
        """
        if not check_numeric(qty):
            raise SanitizationError("Quantity must be numeric")
        if qty <= 0:
            raise SanitizationError("Quantity must be greater than zero")
        self._qty = int(qty)

    @property
    def option(self) -> StockOption:
        """Stock option selected

        :returns: Stock Option
        :rtype: StockOption
        """
        return self._option

    @option.setter
    def option(self, option: StockOption):
        """Setter for the stock option

        :param option: Stock Option buyed
        :type option: StockOption
        """
        self._option = option

    def balance(self) -> float:
        """Computes the balance for this stock option

        :returns: Balance
        :rtype: float
        """
        return round(self.qty * self.option.price, 2)
