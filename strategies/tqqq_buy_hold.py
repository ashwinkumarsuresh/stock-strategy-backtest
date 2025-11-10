"""
TQQQ Buy & Hold Strategy with Monthly DCA
Simple strategy that buys and holds TQQQ with monthly dollar-cost averaging
"""

import pandas as pd
import numpy as np
from datetime import datetime
import sys
import os

# Add parent directory to path to import simple_backtest
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from simple_backtest import SimpleBacktester


class TacticalBacktester(SimpleBacktester):
    """Extended backtester with monthly DCA support"""

    def __init__(self, start_date, end_date, initial_cash=1000, monthly_investment=500):
        super().__init__(start_date, end_date, initial_cash)
        self.monthly_investment = monthly_investment
        self.initial_cash_only = initial_cash
        self.months_invested = 0
        self.total_invested = initial_cash
        self.monthly_contributions = []

    def add_monthly_investment(self, date):
        """Add monthly investment to available cash"""
        self.cash += self.monthly_investment
        self.months_invested += 1
        self.total_invested += self.monthly_investment
        self.monthly_contributions.append({
            'date': date,
            'amount': self.monthly_investment
        })
        return True


def tqqq_buy_hold_strategy(backtester, date, prices, data_dict):
    """
    Simple TQQQ buy and hold with monthly DCA

    Args:
        backtester: TacticalBacktester instance
        date: Current date
        prices: Dict of current prices
        data_dict: Dict of full dataframes for all symbols
    """
    symbol = 'TQQQ'

    if symbol not in prices:
        return

    if date not in data_dict[symbol].index:
        return

    date_idx = data_dict[symbol].index.get_loc(date)

    # Monthly DCA: Add investment on first trading day of each month
    if date_idx > 0:
        prev_date = data_dict[symbol].index[date_idx - 1]
        if date.month != prev_date.month:
            backtester.add_monthly_investment(date)
            print(f"{date.date()}: Monthly investment #{backtester.months_invested} of ${backtester.monthly_investment} added")

    # Get current price
    price = float(prices[symbol])

    # Buy TQQQ with available cash (keep small buffer)
    if backtester.cash > price * 2:  # Only buy if we have enough for at least 2 shares
        shares_to_buy = int((backtester.cash * 0.99) / price)
        if shares_to_buy > 0:
            backtester.buy(symbol, shares_to_buy, price)
            print(f"{date.date()}: Bought {shares_to_buy} shares of TQQQ @ ${price:.2f}")


def run_backtest(start_date, end_date, initial_cash=1000, monthly_investment=500, verbose=True):
    """
    Run the TQQQ buy & hold backtest

    Args:
        start_date: Start date for backtest
        end_date: End date for backtest
        initial_cash: Initial capital
        monthly_investment: Monthly DCA amount
        verbose: Print detailed output

    Returns:
        Dictionary with backtest results
    """
    if verbose:
        print("="*70)
        print("TQQQ BUY & HOLD STRATEGY")
        print("="*70)
        print("Strategy: Buy and hold TQQQ with monthly dollar-cost averaging")
        print("="*70)

    # Create backtester
    bt = TacticalBacktester(
        start_date=start_date,
        end_date=end_date,
        initial_cash=initial_cash,
        monthly_investment=monthly_investment
    )

    # Download data
    if verbose:
        print("\nDownloading TQQQ data...")

    tqqq_data = bt.get_data('TQQQ')

    if tqqq_data is None:
        print("ERROR: Could not download TQQQ data")
        return None

    if verbose:
        print(f"Data range: {tqqq_data.index[0].date()} to {tqqq_data.index[-1].date()}")
        print("\nRunning backtest...")

    # Create strategy wrapper
    def strategy_wrapper(backtester, date, prices):
        tqqq_buy_hold_strategy(backtester, date, prices, {'TQQQ': tqqq_data})

    # Run strategy
    bt.run_strategy(strategy_wrapper, {'TQQQ': tqqq_data})

    # Get results
    results = bt.get_results()

    # Calculate additional metrics
    net_profit = results['Final Portfolio Value'] - bt.total_invested
    roi = (net_profit / bt.total_invested) * 100

    # Get benchmark comparison
    tqqq_initial_val = tqqq_data.iloc[0]['Close']
    tqqq_initial = float(tqqq_initial_val.iloc[0] if isinstance(tqqq_initial_val, pd.Series) else tqqq_initial_val)

    tqqq_final_val = tqqq_data.iloc[-1]['Close']
    tqqq_final = float(tqqq_final_val.iloc[0] if isinstance(tqqq_final_val, pd.Series) else tqqq_final_val)

    tqqq_return = ((tqqq_final - tqqq_initial) / tqqq_initial) * 100

    # Compile comprehensive results
    comprehensive_results = {
        'backtest': bt,
        'results': results,
        'initial_cash': bt.initial_cash_only,
        'monthly_investment': bt.monthly_investment,
        'months_invested': bt.months_invested,
        'total_invested': bt.total_invested,
        'final_value': results['Final Portfolio Value'],
        'net_profit': net_profit,
        'roi': roi,
        'sharpe_ratio': results['Sharpe Ratio'],
        'max_drawdown': results['Max Drawdown (%)'],
        'num_trades': results['Number of Trades'],
        'tqqq_benchmark': tqqq_return,
        'trades': bt.trades,
        'portfolio_history': results['Portfolio History']
    }

    if verbose:
        print("\n" + "="*70)
        print("BACKTEST RESULTS")
        print("="*70)
        print(f"Period:                  {start_date} to {end_date}")
        print(f"Initial Capital:         ${initial_cash:,.2f}")
        print(f"Monthly Investment:      ${monthly_investment:,.2f}")
        print(f"Months Invested:         {bt.months_invested}")
        print(f"Total Invested:          ${bt.total_invested:,.2f}")
        print()
        print(f"Final Portfolio Value:   ${results['Final Portfolio Value']:,.2f}")
        print(f"Net Profit/Loss:         ${net_profit:,.2f}")
        print(f"Return on Investment:    {roi:.2f}%")
        print()
        print(f"Sharpe Ratio:            {results['Sharpe Ratio']:.2f}")
        print(f"Max Drawdown:            {results['Max Drawdown (%)']:.2f}%")
        print(f"Number of Trades:        {results['Number of Trades']}")
        print()
        print(f"TQQQ Buy & Hold:         {tqqq_return:.2f}%")
        print("="*70)

        # Show final position
        print("\nFINAL POSITION:")
        if 'TQQQ' in bt.positions:
            tqqq_shares = bt.positions['TQQQ']
            tqqq_value = tqqq_shares * tqqq_final
            print(f"  TQQQ: {tqqq_shares} shares @ ${tqqq_final:.2f} = ${tqqq_value:,.2f}")
        print(f"  Cash: ${bt.cash:.2f}")

    return comprehensive_results


# Run the backtest when called directly
if __name__ == "__main__":
    results = run_backtest(
        start_date="2022-06-12",
        end_date="2024-12-31",
        initial_cash=1000,
        monthly_investment=500,
        verbose=True
    )

    if results:
        print("\nGenerating chart...")
        results['backtest'].plot_results()
