from dataclasses import dataclass
from typing import override

from wallstreet.domain.errors import SanitizationError
from wallstreet.domain.stock import Stock
from wallstreet.domain.stock_option import StockOption
from wallstreet.domain.target import Target
from wallstreet.domain.utils import check_numeric, compare_weight_equality


@dataclass
class Portfolio:
    _stocks: list[Stock]
    _targets: list[Target]
    _stock_map: dict[str, Stock]
    _target_map: dict[str, Target]

    def __init__(self, stocks: list[Stock], targets: list[Target]):
        self.stocks = stocks
        self.targets = targets

    @override
    def __str__(self) -> str:
        return f"Portfolio(total={self.total()}, balance={self.balance()})"

    @property
    def stocks(self) -> list[Stock]:
        """Stocks on the client's portfolio

        :returns: Stocks
        :rtype: list[Stock]
        """
        return self._stocks

    @stocks.setter
    def stocks(self, stocks: list[Stock]):
        """Setter for stocks, maps the current stocks on creation.

        :param stocks: Stock Buyed
        :rtype: list[Stock]
        """
        self._stocks = stocks
        map: dict[str, Stock] = {}
        for stock in stocks:
            name = stock.option.name
            if name not in map:
                map[name] = stock
                continue
            map[name].qty += stock.qty
        self._stock_map = map

    @property
    def stock_map(self) -> dict[str, Stock]:
        """Returns the stock hash map

        :returns: Stock Hash Map for easy requests
        :rtype: dict[str, Stock]
        """
        return self._stock_map

    @property
    def targets(self) -> list[Target]:
        """Returns the stock option desired target

        :returns: Option Target
        :rtype: list[Target]
        """
        return self._targets

    @targets.setter
    def targets(self, targets: list[Target]):
        """Setter for targets, validates that the weights adds up
        to 100%

        :param targets: Stock targets
        :type: list[Target]

        :raises SanizationError: If the targets don't add up to
            100%
        """
        if not targets:
            self._targets = []
            self._target_map = {}
            return

        if not self._check_target_sum(targets):
            raise SanitizationError("Targets must sum 100%")

        self._targets = targets
        hash_map: dict[str, Target] = {}
        for target in targets:
            name = target.option.name
            if name not in hash_map:
                hash_map[name] = target
                continue
        self._target_map = hash_map

    @property
    def target_map(self) -> dict[str, Target]:
        """Returns the target hashmap

        :returns: Targets Hashmap
        :rtype: dict[str, Target]
        """
        return self._target_map

    def allocated(self) -> dict[str, float]:
        """Computes the current distribution of options in the
        portfolio

        :returns: Stock Distribution
        :rtype: dict[str, float]
        """
        balance = self.balance()
        hash_map: dict[str, float] = {}
        cumulative = 0
        for i, stock in enumerate(self.stocks):
            if i == len(self.stocks) - 1:
                hash_map[stock.option.name] = round(100.0 - cumulative, 2)
                continue
            weight = round(100 * (stock.balance() / balance), 2)
            hash_map[stock.option.name] = weight
            cumulative += weight
        return hash_map

    def target_distribution(self) -> dict[str, float]:
        """Computes the target distribution for the portfolio.

        :returns: Target Distribution
        :rtype: dict[str, float]
        """
        map: dict[str, float] = {}
        for target in self.targets:
            map[target.option.name] = target.weight
        return map

    def total(self) -> int:
        """Amount of individual stocks in the portfolio

        :returns: Total Amount of stocks
        :rtype: int
        """
        return sum([s.qty for s in self.stocks])

    def balance(self) -> float:
        """Balance of this account

        :returns: Balance
        :rtype: float
        """
        return sum([s.balance() for s in self.stocks])

    def buy(self, option: StockOption, qty: int):
        """Buys a new option into the portfolio, if the option is
        already bought we only update the quantity, else we create
        the stock from the ground up.

        :param option: Stock Option to buy
        :type option: StockOption

        :param qty: Quantity to purchase
        :type qty: int
        """
        if option.name not in self.stock_map.keys():
            self.stocks = [*self.stocks, Stock(option=option, qty=qty)]
            return

        if not check_numeric(qty):
            raise SanitizationError("Quantity to buy must be numeric")

        qty = int(qty)
        if qty <= 0:
            raise SanitizationError("Cannot buy negative or zero stocks")

        self.stock_map[option.name].qty += qty

    def sell(self, option: StockOption, qty: int):
        """Sells the given stock option from our portfolio.
        If we don't even have the stock option in our portfolio, we
        do nothing.

        :param option: Stock Option to sell
        :type option: StockOption

        :param qty: Quantity to sell
        :type qty: int
        """
        if option.name not in self.stock_map.keys():
            return

        if not check_numeric(qty):
            raise SanitizationError("Quantity to sell must be a numeric value")

        qty = int(qty)
        if qty <= 0:
            raise SanitizationError("Cannot sell zero or negative")

        stock = self.stock_map[option.name]
        if qty > stock.qty:
            raise SanitizationError("Cannot sell more than we have")

        stock.qty -= qty

    def rebalance(self):
        """Gives instructionis on what to buy/sell to reach the
        portfolio targets.
        """
        if self.is_balanced():
            return

        balance = self.balance()
        print(f"With your current balance of ${balance} you should...")

        instructions = []
        allocated = self.allocated()
        targets = self.target_distribution()
        for target, target_weight in targets.items():
            if target not in allocated.keys():
                amount = round((balance * target_weight / 100), 2)
                shares = int(amount / self._target_map[target].option.price)
                instructions.append(
                    f"Buy ${amount} ({shares} shares) of {target}"
                )
                continue

            weight = allocated[target]
            if compare_weight_equality(weight, target_weight, 2.0):
                continue

            diff = round(target_weight - weight, 2)
            stock = self.stock_map[target]
            amount = round((balance * diff / 100), 2)
            qty = int(amount / stock.option.price)
            print(stock.balance(), diff, stock, amount, qty)
            if diff < 0:
                instructions.append(
                    f"Sell ${amount} ({qty} shares) of {target}"
                )
            else:
                instructions.append(f"Buy ${amount} ({qty} shares) of {target}")

        for instruction in instructions:
            print(instruction)

    def rebalanced(self) -> "Portfolio":
        """Returns a balanced portfolio with the correct allocated stocks

        :returns: Balanced Portfolio
        :rtype: Portfolio
        """
        if self.is_balanced():
            return self

        stocks: list[Stock] = []

        balance = self.balance()
        allocated = self.allocated()
        targets = self.target_distribution()
        for target, target_weight in targets.items():
            if target not in allocated.keys():
                amount = round((balance * target_weight / 100), 2)
                shares = int(amount / self._target_map[target].option.price)
                print(f"Buy {shares} of {target}")
                stocks.append(
                    Stock(option=self._target_map[target].option, qty=shares)
                )
                continue

            stock = self._stock_map[target]
            weight = allocated[target]
            if compare_weight_equality(weight, target_weight, 2.0):
                stocks.append(stock)
                continue

            diff = round(target_weight - weight, 2)
            amount = round((balance * diff / 100), 2)
            shares = int(amount / stock.option.price)
            if diff < 0:
                print(f"Sell {shares} of {target}")
            else:
                print(f"Buy {shares} of {target}")
            stocks.append(Stock(option=stock.option, qty=stock.qty + shares))

        return Portfolio(stocks=stocks, targets=self.targets)

    def is_balanced(self) -> bool:
        """Checks if the portfolio's allocated stock are balanced relative
        to the targets the user has. A portfolio is considered balanced
        between a tolerance of +- 2.0

        :returns: If the portfolio is balanced
        :rtype: bool
        """
        balanced = True
        current = self.allocated()
        target = self.target_distribution()

        for key, weight in current.items():
            if key not in target.keys():
                balanced = False
                break

            target_weight = target[key]
            if not compare_weight_equality(weight, target_weight, 2.0):
                balanced = False
                break

        return balanced

    def _check_target_sum(self, targets: list[Target]) -> bool:
        """Checks that the targets weight sum to 100%

        :param targets: Targets to get
        :type targets: list[Target]

        :returns: Whenever the target weight is correct.
        :rtype: bool
        """
        if not targets:
            return False

        total: float = sum([t.weight for t in targets])
        if total != 100.00:
            return False

        return True
