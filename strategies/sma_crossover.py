"""
Simple Moving Average Crossover Strategy
A classic technical analysis strategy using SMA crossovers
"""

import pandas as pd
import numpy as np
from simple_backtest import SimpleBacktester


def sma_crossover_strategy(backtester, date, prices, sma_short, sma_long, data):
    """
    SMA Crossover Strategy:
    - Buy when short-term SMA crosses above long-term SMA (golden cross)
    - Sell when short-term SMA crosses below long-term SMA (death cross)
    """
    symbol = 'SPY'

    if symbol not in prices:
        return

    # Add monthly investment if applicable
    backtester.add_monthly_investment(date)

    # Get current date index
    date_idx = data[symbol].index.get_loc(date)

    # Need enough data to calculate SMAs
    if date_idx < sma_long:
        return

    # Calculate SMAs
    close_prices = data[symbol]['Close'].iloc[:date_idx+1]
    short_sma = float(close_prices.rolling(window=sma_short).mean().iloc[-1])
    long_sma = float(close_prices.rolling(window=sma_long).mean().iloc[-1])

    # Previous day's SMAs for crossover detection
    if date_idx > 0:
        prev_short_sma = float(close_prices.rolling(window=sma_short).mean().iloc[-2])
        prev_long_sma = float(close_prices.rolling(window=sma_long).mean().iloc[-2])
    else:
        return

    price = float(prices[symbol])
    position = backtester.positions.get(symbol, 0)

    # Golden Cross: Buy signal
    if prev_short_sma <= prev_long_sma and short_sma > long_sma:
        if position == 0:  # Not currently holding
            shares_to_buy = int(backtester.cash / price)
            if shares_to_buy > 0:
                backtester.buy(symbol, shares_to_buy, price)
                print(f"{date.date()}: GOLDEN CROSS - Bought {shares_to_buy} shares at ${price:.2f}")
                print(f"  Short SMA: ${short_sma:.2f}, Long SMA: ${long_sma:.2f}")

    # Death Cross: Sell signal
    elif prev_short_sma >= prev_long_sma and short_sma < long_sma:
        if position > 0:  # Currently holding
            backtester.sell(symbol, position, price)
            print(f"{date.date()}: DEATH CROSS - Sold {position} shares at ${price:.2f}")
            print(f"  Short SMA: ${short_sma:.2f}, Long SMA: ${long_sma:.2f}")


# Run the backtest
if __name__ == "__main__":
    print("="*60)
    print("SMA CROSSOVER STRATEGY BACKTEST")
    print("="*60)
    print("Strategy: Buy on golden cross (SMA 50 > SMA 200)")
    print("          Sell on death cross (SMA 50 < SMA 200)")
    print("="*60)

    # Create backtester
    bt = SimpleBacktester(
        start_date="2018-01-01",  # Extended period to see more signals
        end_date="2023-12-31",
        initial_cash=100000
    )

    # Download data
    print("\nDownloading SPY data...")
    spy_data = bt.get_data('SPY')

    if spy_data is not None:
        # Define SMA periods
        SMA_SHORT = 50
        SMA_LONG = 200

        print(f"\nRunning backtest with {SMA_SHORT}-day and {SMA_LONG}-day SMAs...")
        print()

        # Create a wrapper function to pass additional parameters
        def strategy_wrapper(backtester, date, prices):
            sma_crossover_strategy(
                backtester, date, prices,
                SMA_SHORT, SMA_LONG,
                {'SPY': spy_data}
            )

        bt.run_strategy(strategy_wrapper, {'SPY': spy_data})

        # Get and display results
        results = bt.get_results()

        print("\n" + "="*60)
        print("BACKTEST RESULTS")
        print("="*60)
        print(f"Strategy:              SMA Crossover ({SMA_SHORT}/{SMA_LONG})")
        print(f"Period:                {bt.start_date} to {bt.end_date}")
        print(f"Initial Cash:          ${results['Initial Cash']:,.2f}")
        print(f"Final Portfolio Value: ${results['Final Portfolio Value']:,.2f}")
        print(f"Total Return:          {results['Total Return (%)']:.2f}%")
        print(f"Sharpe Ratio:          {results['Sharpe Ratio']:.2f}")
        print(f"Max Drawdown:          {results['Max Drawdown (%)']:.2f}%")
        print(f"Number of Trades:      {results['Number of Trades']}")
        print("="*60)

        # Show all trades
        print("\nTrade History:")
        print("-" * 60)
        for i, trade in enumerate(bt.trades, 1):
            action = trade['action']
            shares = trade['shares']
            symbol = trade['symbol']
            price = trade['price']
            print(f"{i}. {action} {shares} shares of {symbol} at ${price:.2f}")
        print("-" * 60)

        # Compare with buy-and-hold
        initial_price = float(spy_data.iloc[0]['Close'])
        final_price = float(spy_data.iloc[-1]['Close'])
        bh_return = ((final_price - initial_price) / initial_price) * 100

        print(f"\nBuy-and-Hold Return:   {bh_return:.2f}%")
        print(f"Strategy Return:       {results['Total Return (%)']:.2f}%")
        print(f"Outperformance:        {results['Total Return (%)'] - bh_return:.2f}%")

        # Plot results
        print("\nGenerating chart...")
        bt.plot_results()
