from dataclasses import dataclass
from typing import override

from wallstreet.domain.errors import SanitizationError
from wallstreet.domain.stock_option import StockOption
from wallstreet.domain.utils import check_numeric


@dataclass
class Target:
    _option: StockOption
    _weight: float

    @override
    def __str__(self) -> str:
        return f"Target(option={self.option}, weight={self.weight})"

    def __init__(self, option: StockOption, weight: int | float):
        self.option = option
        self.weight = weight

    @property
    def option(self) -> StockOption:
        """Stock Option selected

        :returns: Stock Option
        :rtype: StockOption
        """
        return self._option

    @option.setter
    def option(self, option: StockOption) -> None:
        """Setter for the stock option

        :param option: Stock Option
        :type option: StockOption
        """
        self._option = option

    @property
    def weight(self) -> float:
        """Returns the current weight

        :returns: Weight
        :rtype: float
        """
        return self._weight

    @weight.setter
    def weight(self, weight: float):
        """Setter for weight, verifies that the value passed is numeric
        and also checks that it's within 0-100 range.

        :param weight: Weight
        :type weight: float
        """
        if not check_numeric(weight):
            raise SanitizationError("Target weight must be numeric value")
        if weight < 0:
            raise SanitizationError("Target weight cannot be less than zero")
        if weight > 100:
            raise SanitizationError("Target weight cannot be more than 100%")
        self._weight = round(float(weight), 2)
