"""
Custom Investment History Backtest
Replays actual investment schedule with TQQQ Tactical Strategy

This is an EXAMPLE file. Copy to custom_investment_backtest.py and add your own investment history.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'strategies'))
from tqqq_tactical import tqqq_tactical_strategy
from simple_backtest import SimpleBacktester


# Example investment history (replace with your own)
# Format: (date_string, amount) where negative amounts are withdrawals
INVESTMENT_HISTORY = [
    # Example: Regular monthly investments with some larger deposits
    ('2022-11-01', 1000),   # Initial investment
    ('2022-12-01', 500),    # Monthly DCA
    ('2023-01-01', 500),
    ('2023-02-01', 500),
    ('2023-03-01', 500),
    ('2023-04-01', 500),
    ('2023-05-01', 500),
    ('2023-06-01', 500),
    ('2023-07-01', 500),
    ('2023-08-01', 500),
    ('2023-09-01', 500),
    ('2023-10-01', 500),
    ('2023-11-01', 500),
    ('2023-12-01', 500),
    ('2024-01-01', 500),
    ('2024-02-01', 500),
    ('2024-03-01', 500),
    ('2024-04-01', 500),
    ('2024-05-01', 500),
    ('2024-06-01', 500),
    ('2024-07-01', 500),
    ('2024-08-01', 500),
    ('2024-09-01', 500),
    ('2024-10-01', 500),
    # Example withdrawal (uncomment to use)
    # ('2024-06-15', -1000),  # Withdrawal example
]


class CustomInvestmentBacktester(SimpleBacktester):
    """Backtest with custom investment schedule"""

    def __init__(self, start_date, end_date):
        super().__init__(start_date, end_date)
        self.investment_schedule = []
        self.scheduled_investments = {}

    def set_investment_schedule(self, schedule):
        """Set investment schedule as list of (date, amount) tuples"""
        self.investment_schedule = schedule
        # Convert to dict for faster lookup
        for date_str, amount in schedule:
            date = pd.Timestamp(date_str)
            if date not in self.scheduled_investments:
                self.scheduled_investments[date] = 0
            self.scheduled_investments[date] += amount

    def add_scheduled_investment(self, date):
        """Add scheduled investment if one exists for this date"""
        if date in self.scheduled_investments:
            amount = self.scheduled_investments[date]
            if amount > 0:
                self.cash += amount
                self.total_invested += amount
                if self.verbose:
                    print(f"{date.strftime('%Y-%m-%d')}: 💰 Added ${amount:,.2f} (Total invested: ${self.total_invested:,.2f})")
            elif amount < 0:
                # Withdrawal
                withdrawal = abs(amount)
                self.cash -= withdrawal
                self.total_withdrawn += withdrawal
                if self.verbose:
                    print(f"{date.strftime('%Y-%m-%d')}: 💸 Withdrew ${withdrawal:,.2f} (Total withdrawn: ${self.total_withdrawn:,.2f})")


def main():
    """Run backtest with custom investment schedule"""

    # Date range
    start_date = '2022-11-01'
    end_date = '2025-11-01'

    # Create backtester with custom schedule
    bt = CustomInvestmentBacktester(start_date, end_date)
    bt.set_investment_schedule(INVESTMENT_HISTORY)

    # Download market data
    print("Downloading market data...")
    qqq_data = bt.get_data('QQQ')
    tqqq_data = bt.get_data('TQQQ')
    shy_data = bt.get_data('SHY')

    if not all([qqq_data is not None, tqqq_data is not None, shy_data is not None]):
        print("Error downloading data")
        return

    data_dict = {'QQQ': qqq_data, 'TQQQ': tqqq_data, 'SHY': shy_data}

    # Strategy wrapper that adds scheduled investments
    def strategy_with_schedule(backtester, date, prices):
        # Add scheduled investment if any
        backtester.add_scheduled_investment(date)

        # Run tactical strategy
        tqqq_tactical_strategy(backtester, date, prices, data_dict, sma_short=20, sma_long=100)

    # Run backtest
    print("\nRunning TQQQ Tactical Strategy with Custom Investment Schedule...")
    bt.run_strategy(strategy_with_schedule, data_dict)

    # Display results
    print("\n" + "="*80)
    print("CUSTOM INVESTMENT SCHEDULE RESULTS")
    print("="*80)

    results = bt.get_results()

    print(f"\nInvestment Summary:")
    print(f"  Total Deposits:     ${results['total_invested']:,.2f}")
    print(f"  Total Withdrawals:  ${results['total_withdrawn']:,.2f}")
    print(f"  Net Invested:       ${results['total_invested'] - results['total_withdrawn']:,.2f}")

    print(f"\nFinal Portfolio:")
    print(f"  Portfolio Value:    ${results['final_value']:,.2f}")
    print(f"  Cash:               ${results['cash']:,.2f}")
    print(f"  Net Profit:         ${results['net_profit']:,.2f}")
    print(f"  ROI:                {results['roi']:.2f}%")

    print(f"\nRisk Metrics:")
    print(f"  Max Drawdown:       {results['max_drawdown']:.2f}%")
    print(f"  Sharpe Ratio:       {results['sharpe_ratio']:.2f}")
    print(f"  Volatility:         {results['volatility']:.2f}%")

    # Calculate average monthly return
    portfolio_df = results['portfolio_history']
    monthly_returns = portfolio_df['Portfolio Value'].resample('ME').last().pct_change()
    avg_monthly_return = monthly_returns.mean() * 100
    print(f"  Avg Monthly Return: {avg_monthly_return:.2f}%")

    print("\n" + "="*80)


if __name__ == "__main__":
    main()
