"""
TQQQ Self-Signal Stable Tactical Strategy (20/100 MA)
Uses TQQQ's own price relative to its moving averages

Entry/Exit Logic:
- SELL (TQQQ → SHY): When TQQQ price drops below 100-day MA
- BUY (SHY → TQQQ): When TQQQ price rises above 20-day MA
- Creates a wider buffer zone between 20-100 MA for more stable signals
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(__file__))
from simple_backtest import SimpleBacktester


def tqqq_self_signal_stable_strategy(backtester, date, prices, data_dict, sma_short=20, sma_long=100):
    """
    TQQQ Self-Signal Stable Tactical Strategy

    Args:
        backtester: SimpleBacktester instance
        date: Current date
        prices: Dict of current prices
        data_dict: Dict of dataframes with historical data
        sma_short: Short MA for buy signal (default 20)
        sma_long: Long MA for sell signal (default 100)
    """
    tqqq_symbol = 'TQQQ'
    shy_symbol = 'SHY'

    # Add monthly investment if applicable
    added_investment = backtester.add_monthly_investment(date)
    if added_investment and backtester.verbose:
        print(f"{date.strftime('%Y-%m-%d')}: Monthly investment #{backtester.months_invested} of ${backtester.monthly_investment} added")
        print(f"  Total invested: ${backtester.total_invested:,.2f}, Cash available: ${backtester.cash:.2f}")

    # Get TQQQ data up to current date
    tqqq_data = data_dict[tqqq_symbol].loc[:date]

    # Need enough data for long MA
    if len(tqqq_data) < sma_long:
        # During warmup, just buy and hold TQQQ
        if backtester.cash > prices[tqqq_symbol] * 2:
            shares_to_buy = int((backtester.cash * 0.99) / prices[tqqq_symbol])
            if shares_to_buy > 0:
                portfolio_val = backtester.get_total_portfolio_value(prices)
                backtester.buy(tqqq_symbol, shares_to_buy, prices[tqqq_symbol], date=date,
                             indicator="Warmup period - TQQQ accumulation", portfolio_value=portfolio_val)
                if backtester.verbose:
                    print(f"{date.strftime('%Y-%m-%d')}: Warmup - Bought {shares_to_buy} shares of {tqqq_symbol} @ ${prices[tqqq_symbol]:.2f}")
        return

    # Calculate TQQQ's moving averages
    tqqq_price = float(prices[tqqq_symbol])
    ma_short = float(tqqq_data['Close'].rolling(window=sma_short).mean().iloc[-1])
    ma_long = float(tqqq_data['Close'].rolling(window=sma_long).mean().iloc[-1])

    # Current position
    tqqq_shares = backtester.positions.get(tqqq_symbol, 0)
    shy_shares = backtester.positions.get(shy_symbol, 0)

    # Invest monthly deposit immediately based on current position
    if added_investment:
        if tqqq_shares > 0:
            # Currently in TQQQ - buy more TQQQ with monthly deposit
            if backtester.cash > tqqq_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if shares_to_buy > 0:
                    portfolio_val = backtester.get_total_portfolio_value(prices)
                    backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price, date=date,
                                 indicator=f"Monthly DCA into TQQQ", portfolio_value=portfolio_val)
                    if backtester.verbose:
                        print(f"{date.strftime('%Y-%m-%d')}: Invested monthly deposit - Bought {shares_to_buy} shares of TQQQ @ ${tqqq_price:.2f}")
        elif shy_shares > 0:
            # Currently in SHY - buy more SHY with monthly deposit
            if backtester.cash > prices[shy_symbol] * 2:
                shares_to_buy = int((backtester.cash * 0.99) / prices[shy_symbol])
                if shares_to_buy > 0:
                    portfolio_val = backtester.get_total_portfolio_value(prices)
                    backtester.buy(shy_symbol, shares_to_buy, prices[shy_symbol], date=date,
                                 indicator=f"Monthly DCA into SHY", portfolio_value=portfolio_val)
                    if backtester.verbose:
                        print(f"{date.strftime('%Y-%m-%d')}: Invested monthly deposit - Bought {shares_to_buy} shares of SHY @ ${prices[shy_symbol]:.2f}")

    # Determine signal
    # SELL: TQQQ price drops below long MA (100-day)
    # BUY: TQQQ price rises above short MA (20-day)

    if tqqq_shares > 0:
        # Currently in TQQQ - check if we should sell
        if tqqq_price < ma_long:
            # SELL SIGNAL: Switch to SHY
            indicator_msg = f"TQQQ ${tqqq_price:.2f} < {sma_long}MA ${ma_long:.2f}"
            backtester.sell(tqqq_symbol, tqqq_shares, tqqq_price, date=date, indicator=indicator_msg)

            # Buy SHY with proceeds
            if backtester.cash > prices[shy_symbol] * 2:
                shy_to_buy = int((backtester.cash * 0.99) / prices[shy_symbol])
                if shy_to_buy > 0:
                    portfolio_val = backtester.get_total_portfolio_value(prices)
                    backtester.buy(shy_symbol, shy_to_buy, prices[shy_symbol], date=date,
                                 indicator="Switch to SHY (safety)", portfolio_value=portfolio_val)
                    if backtester.verbose:
                        print(f"{date.strftime('%Y-%m-%d')}: SWITCHED to SHY - Bought {shy_to_buy} shares @ ${prices[shy_symbol]:.2f}")
                        print(f"  Signal: TQQQ Price=${tqqq_price:.2f}, MA{sma_short}=${ma_short:.2f}, MA{sma_long}=${ma_long:.2f}")

    elif shy_shares > 0:
        # Currently in SHY - check if we should buy TQQQ
        if tqqq_price > ma_short:
            # BUY SIGNAL: Switch to TQQQ
            indicator_msg = f"TQQQ ${tqqq_price:.2f} > {sma_short}MA ${ma_short:.2f}"
            backtester.sell(shy_symbol, shy_shares, prices[shy_symbol], date=date, indicator=indicator_msg)

            # Buy TQQQ with proceeds
            if backtester.cash > tqqq_price * 2:
                tqqq_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if tqqq_to_buy > 0:
                    portfolio_val = backtester.get_total_portfolio_value(prices)
                    backtester.buy(tqqq_symbol, tqqq_to_buy, tqqq_price, date=date,
                                 indicator="Switch to TQQQ (risk-on)", portfolio_value=portfolio_val)
                    if backtester.verbose:
                        print(f"{date.strftime('%Y-%m-%d')}: SWITCHED to TQQQ - Bought {tqqq_to_buy} shares @ ${tqqq_price:.2f}")
                        print(f"  Signal: TQQQ Price=${tqqq_price:.2f}, MA{sma_short}=${ma_short:.2f}, MA{sma_long}=${ma_long:.2f}")

    else:
        # No position - start with TQQQ if above short MA, else SHY
        if tqqq_price > ma_short:
            if backtester.cash > tqqq_price * 2:
                tqqq_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if tqqq_to_buy > 0:
                    portfolio_val = backtester.get_total_portfolio_value(prices)
                    backtester.buy(tqqq_symbol, tqqq_to_buy, tqqq_price, date=date,
                                 indicator="Initial TQQQ position", portfolio_value=portfolio_val)
                    if backtester.verbose:
                        print(f"{date.strftime('%Y-%m-%d')}: ADDED to TQQQ - {tqqq_to_buy} shares @ ${tqqq_price:.2f}")
        else:
            if backtester.cash > prices[shy_symbol] * 2:
                shy_to_buy = int((backtester.cash * 0.99) / prices[shy_symbol])
                if shy_to_buy > 0:
                    portfolio_val = backtester.get_total_portfolio_value(prices)
                    backtester.buy(shy_symbol, shy_to_buy, prices[shy_symbol], date=date,
                                 indicator="Initial SHY position", portfolio_value=portfolio_val)
                    if backtester.verbose:
                        print(f"{date.strftime('%Y-%m-%d')}: ADDED to SHY - {shy_to_buy} shares @ ${prices[shy_symbol]:.2f}")


def run_backtest(start_date, end_date, initial_cash=1000, monthly_investment=500, verbose=True):
    """Run TQQQ Self-Signal Stable Tactical backtest"""

    bt = SimpleBacktester(start_date, end_date, initial_cash, monthly_investment)
    bt.verbose = verbose

    # Download data
    tqqq_data = bt.get_data('TQQQ')
    shy_data = bt.get_data('SHY')

    if tqqq_data is None or shy_data is None:
        return None

    data_dict = {'TQQQ': tqqq_data, 'SHY': shy_data}

    # Run strategy
    def strategy_wrapper(backtester, date, prices):
        tqqq_self_signal_stable_strategy(backtester, date, prices, data_dict, 20, 100)

    bt.run_strategy(strategy_wrapper, data_dict)

    results = bt.get_results()
    results['backtest'] = bt  # Add backtester object for additional metrics
    return results


if __name__ == "__main__":
    # Test the strategy
    start = '2022-11-01'
    end = '2025-11-01'

    print("Running TQQQ Self-Signal Stable Tactical Strategy (20/100 MA)...")
    print("="*80)

    results = run_backtest(start, end, initial_cash=1000, monthly_investment=500, verbose=True)

    if results:
        print("\n" + "="*80)
        print("RESULTS")
        print("="*80)
        print(f"Total Return: {results['Total Return (%)']:.2f}%")
        print(f"Final Value: ${results['Final Portfolio Value']:,.2f}")
        print(f"Sharpe Ratio: {results['Sharpe Ratio']:.2f}")
        print(f"Max Drawdown: {results['Max Drawdown (%)']:.2f}%")
        print(f"Total Trades: {results['Number of Trades']}")
