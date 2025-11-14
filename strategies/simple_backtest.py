"""
Simple backtesting framework without Lean CLI dependency
Uses yfinance for data and implements basic backtesting logic
"""

import pandas as pd
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt


class SimpleBacktester:
    """
    A simple backtesting framework for testing strategies locally
    """

    def __init__(self, start_date, end_date, initial_cash=100000, monthly_investment=0):
        self.start_date = start_date
        self.end_date = end_date
        self.initial_cash = initial_cash
        self.monthly_investment = monthly_investment
        self.cash = initial_cash
        self.positions = {}
        self.portfolio_value = []
        self.invested_history = []  # Track cumulative invested amount over time
        self.dates = []
        self.trades = []
        self.months_invested = 0
        self.total_invested = initial_cash
        self.last_investment_month = None

    def get_data(self, symbol):
        """
        Download historical data for a symbol
        Requires yfinance: pip install yfinance
        """
        try:
            import yfinance as yf
            data = yf.download(symbol, start=self.start_date, end=self.end_date, progress=False)
            return data
        except ImportError:
            print("Please install yfinance: pip install yfinance")
            return None

    def buy(self, symbol, shares, price, date=None, indicator=None, portfolio_value=None):
        """Buy shares at given price"""
        cost = shares * price
        if cost <= self.cash:
            self.cash -= cost
            if symbol in self.positions:
                self.positions[symbol] += shares
            else:
                self.positions[symbol] = shares

            trade_record = {
                'action': 'BUY',
                'symbol': symbol,
                'shares': shares,
                'price': price,
                'cost': cost
            }
            if date is not None:
                trade_record['date'] = date
            if indicator is not None:
                trade_record['indicator'] = indicator
            if portfolio_value is not None:
                trade_record['portfolio_value'] = portfolio_value

            self.trades.append(trade_record)
            return True
        return False

    def sell(self, symbol, shares, price, date=None, indicator=None, portfolio_value=None):
        """Sell shares at given price"""
        if symbol in self.positions and self.positions[symbol] >= shares:
            proceeds = shares * price
            self.cash += proceeds
            self.positions[symbol] -= shares
            if self.positions[symbol] == 0:
                del self.positions[symbol]

            trade_record = {
                'action': 'SELL',
                'symbol': symbol,
                'shares': shares,
                'price': price,
                'proceeds': proceeds
            }
            if date is not None:
                trade_record['date'] = date
            if indicator is not None:
                trade_record['indicator'] = indicator
            if portfolio_value is not None:
                trade_record['portfolio_value'] = portfolio_value

            self.trades.append(trade_record)
            return True
        return False

    def get_position_value(self, symbol, price):
        """Get current value of position"""
        if symbol in self.positions:
            return self.positions[symbol] * price
        return 0

    def get_total_portfolio_value(self, prices):
        """Calculate total portfolio value"""
        total = self.cash
        for symbol, shares in self.positions.items():
            if symbol in prices:
                total += shares * prices[symbol]
        return total

    def add_monthly_investment(self, date):
        """Add monthly investment (DCA) if applicable"""
        if self.monthly_investment > 0:
            current_month = (date.year, date.month)
            if self.last_investment_month is None or self.last_investment_month != current_month:
                self.cash += self.monthly_investment
                self.total_invested += self.monthly_investment
                self.months_invested += 1
                self.last_investment_month = current_month

                # Record as a trade entry
                self.trades.append({
                    'action': 'DEPOSIT',
                    'symbol': 'CASH',
                    'shares': 0,
                    'price': 0,
                    'cost': self.monthly_investment,
                    'date': date,
                    'indicator': f'Monthly investment #{self.months_invested}'
                })
                return True
        return False

    def run_strategy(self, strategy_func, data_dict):
        """
        Run the strategy function with provided data

        Args:
            strategy_func: Function that takes (backtester, date, prices) and makes trades
            data_dict: Dictionary of {symbol: DataFrame} with price data
        """
        # Get all unique dates
        all_dates = sorted(set().union(*[set(df.index) for df in data_dict.values()]))

        for date in all_dates:
            # Get prices for this date
            prices = {}
            for symbol, df in data_dict.items():
                if date in df.index:
                    # Extract scalar value from Series
                    price_val = df.loc[date, 'Close']
                    if isinstance(price_val, pd.Series):
                        price_val = price_val.iloc[0]
                    prices[symbol] = float(price_val)

            # Run strategy
            strategy_func(self, date, prices)

            # Record portfolio value and invested amount
            portfolio_val = self.get_total_portfolio_value(prices)
            self.portfolio_value.append(portfolio_val)
            self.invested_history.append(self.total_invested)
            self.dates.append(date)

    def get_results(self):
        """Calculate and return backtest results"""
        df = pd.DataFrame({
            'Date': self.dates,
            'Portfolio Value': self.portfolio_value,
            'Invested': self.invested_history
        })
        df.set_index('Date', inplace=True)

        total_return = (self.portfolio_value[-1] - self.initial_cash) / self.initial_cash * 100

        # Calculate daily returns
        df['Daily Return'] = df['Portfolio Value'].pct_change()

        # Calculate Sharpe ratio (annualized)
        sharpe_ratio = np.sqrt(252) * df['Daily Return'].mean() / df['Daily Return'].std()

        # Calculate max drawdown
        rolling_max = df['Portfolio Value'].expanding().max()
        drawdown = (df['Portfolio Value'] - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100

        results = {
            'Initial Cash': self.initial_cash,
            'Final Portfolio Value': self.portfolio_value[-1],
            'Total Return (%)': total_return,
            'Sharpe Ratio': sharpe_ratio,
            'Max Drawdown (%)': max_drawdown,
            'Number of Trades': len(self.trades),
            'Portfolio History': df
        }

        return results

    def plot_results(self):
        """Plot portfolio value over time"""
        plt.figure(figsize=(12, 6))
        plt.plot(self.dates, self.portfolio_value, label='Portfolio Value', linewidth=2)
        plt.axhline(y=self.initial_cash, color='r', linestyle='--', label='Initial Cash', alpha=0.5)
        plt.xlabel('Date')
        plt.ylabel('Portfolio Value ($)')
        plt.title('Backtest Results')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('backtest_results.png', dpi=300)
        print("Chart saved as 'backtest_results.png'")
        plt.show()


# Example strategy: Buy and Hold SPY
def buy_and_hold_strategy(backtester, date, prices):
    """Simple buy-and-hold strategy"""
    symbol = 'SPY'

    # Buy on first day
    if len(backtester.portfolio_value) == 0 and symbol in prices:
        price = float(prices[symbol])
        shares_to_buy = int(backtester.cash / price)
        if shares_to_buy > 0:
            backtester.buy(symbol, shares_to_buy, price)
            print(f"{date.date()}: Bought {shares_to_buy} shares of {symbol} at ${price:.2f}")


def buy_and_hold_with_dca_strategy(backtester, date, prices):
    """Buy and hold strategy with monthly DCA"""
    symbol = 'SPY'

    if symbol not in prices:
        return

    # Add monthly investment
    backtester.add_monthly_investment(date)

    # Buy with available cash (initial + monthly)
    price = float(prices[symbol])
    if backtester.cash > price * 2:  # Keep some cash for rounding
        shares_to_buy = int((backtester.cash * 0.99) / price)
        if shares_to_buy > 0:
            backtester.buy(symbol, shares_to_buy, price)


# Run the backtest
if __name__ == "__main__":
    print("Setting up backtest...")

    # Create backtester
    bt = SimpleBacktester(
        start_date="2020-01-01",
        end_date="2023-12-31",
        initial_cash=100000
    )

    # Download data
    print("Downloading data...")
    spy_data = bt.get_data('SPY')

    if spy_data is not None:
        # Run strategy
        print("\nRunning backtest...")
        bt.run_strategy(buy_and_hold_strategy, {'SPY': spy_data})

        # Get and display results
        results = bt.get_results()

        print("\n" + "="*50)
        print("BACKTEST RESULTS")
        print("="*50)
        print(f"Initial Cash:          ${results['Initial Cash']:,.2f}")
        print(f"Final Portfolio Value: ${results['Final Portfolio Value']:,.2f}")
        print(f"Total Return:          {results['Total Return (%)']:.2f}%")
        print(f"Sharpe Ratio:          {results['Sharpe Ratio']:.2f}")
        print(f"Max Drawdown:          {results['Max Drawdown (%)']:.2f}%")
        print(f"Number of Trades:      {results['Number of Trades']}")
        print("="*50)

        # Show trades
        print("\nTrades:")
        for trade in bt.trades:
            print(f"  {trade['action']} {trade['shares']} shares of {trade['symbol']} at ${trade['price']:.2f}")

        # Plot results
        print("\nGenerating chart...")
        bt.plot_results()
