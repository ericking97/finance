from dataclasses import dataclass
from typing import override

from wallstreet.domain.errors import SanitizationError
from wallstreet.domain.utils import check_numeric


@dataclass
class StockOption:
    _name: str
    _price: float

    def __init__(self, name: str, price: int | float):
        self.name = name
        self.price = price

    @override
    def __str__(self) -> str:
        return f"StockOption(name={self.name}, price={self.price})"

    @property
    def name(self) -> str:
        """Returns the current stock name

        :returns: Stock Name
        :rtype: str
        """
        return self._name

    @name.setter
    def name(self, name: str) -> None:
        """Setter for name, checks that the value passed is a string
        and also is a four letter code.

        :param name: Name to set
        :rtype name: str

        :raises SanitizationError: If the value passed is not a
            string or if doesn't follow the 4 character rule.
        """
        if not isinstance(name, str):
            raise SanitizationError("Name must be string")
        name = name.strip().upper()
        if len(name) != 4:
            raise SanitizationError("Name must be 4 characters")
        self._name = name

    @property
    def price(self) -> float:
        """Returns the current stock price

        :returns: Stock Price
        :rtype: float
        """
        return self._price

    @price.setter
    def price(self, price: int | float) -> None:
        """Setter for price, sanitizes the input to validate business
        rules.

        :param price: Stock Price
        :type price: int | float

        :raises SanitizationError: If the value passed is not numeric
            (int, float) or if the value is less or equal to zero.
        """
        if not check_numeric(price):
            raise SanitizationError("Price must be numeric")
        price = float(price)
        if price <= 0:
            raise SanitizationError("Price must be greater than zero")
        self._price = round(price, 2)
