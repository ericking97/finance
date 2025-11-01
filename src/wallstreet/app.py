from wallstreet.domain.portfolio import Portfolio
from wallstreet.domain.stock import Stock
from wallstreet.domain.stock_option import StockOption
from wallstreet.domain.target import Target

META = StockOption(
    name="META",
    price=18.54,
)

APPL = StockOption(
    name="APPL",
    price=54.32,
)

AMZN = StockOption(
    name="AMZN",
    price=43.90,
)

portfolio = Portfolio(
    stocks=[
        Stock(qty=10, option=META),
        Stock(qty=5, option=AMZN),
        Stock(qty=3, option=APPL),
    ],
    targets=[
        Target(option=META, weight=56.25),
        Target(option=APPL, weight=43.75),
    ],
)
