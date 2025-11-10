"""
QuantConnect Sample Strategy
A basic buy-and-hold strategy for demonstration purposes
"""

from AlgorithmImports import *


class MyStrategy(QCAlgorithm):
    """
    Basic buy-and-hold strategy that purchases SPY at the start
    and holds it throughout the backtest period.
    """

    def Initialize(self):
        """
        Initialize the algorithm, set up parameters, data subscriptions, etc.
        """
        # Set the start and end dates for backtesting
        self.SetStartDate(2020, 1, 1)
        self.SetEndDate(2023, 12, 31)

        # Set initial cash
        self.SetCash(100000)

        # Add equity data for SPY (S&P 500 ETF)
        self.symbol = self.AddEquity("SPY", Resolution.Daily).Symbol

        # Set benchmark
        self.SetBenchmark("SPY")

        # Track if we've already bought
        self.bought = False

        # Optional: Set brokerage model
        self.SetBrokerageModel(BrokerageName.InteractiveBrokersBrokerage)

        self.Debug("Strategy initialized")

    def OnData(self, data):
        """
        Event handler for processing new data

        Args:
            data: Slice object containing the data for the current time step
        """
        # Check if we have data for our symbol
        if not data.ContainsKey(self.symbol):
            return

        # Simple buy-and-hold: buy once at the beginning
        if not self.bought:
            # Set holdings to 100% of portfolio
            self.SetHoldings(self.symbol, 1.0)
            self.bought = True
            self.Debug(f"Purchased {self.symbol} at {data[self.symbol].Close}")

    def OnEndOfDay(self, symbol):
        """
        Event handler called at the end of each trading day

        Args:
            symbol: The symbol for which the day has ended
        """
        # Log portfolio value at end of day
        if self.bought and symbol == self.symbol:
            self.Debug(f"Portfolio value: ${self.Portfolio.TotalPortfolioValue:.2f}")
