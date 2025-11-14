"""
TQQQ Tactical Allocation Strategy
Based on QQQ 100-day and 20-day moving averages

Strategy Rules:
- Buy TQQQ when: (100-day MA < QQQ open) OR (100-day MA > QQQ open AND 20-day MA < QQQ open)
- Hold SHY when: 100-day MA > QQQ open AND 20-day MA > QQQ open
- Monthly dollar-cost averaging (DCA) on first trading day of each month
"""

import pandas as pd
import numpy as np
from datetime import datetime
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


def tqqq_tactical_strategy(backtester, date, prices, data_dict, sma_short=20, sma_long=100):
    """
    Tactical allocation between TQQQ and SHY based on QQQ moving averages

    Args:
        backtester: TacticalBacktester instance
        date: Current date
        prices: Dict of current prices
        data_dict: Dict of full dataframes for all symbols
        sma_short: Short-term moving average period (default 20)
        sma_long: Long-term moving average period (default 100)
    """

    # Define symbols
    qqq_symbol = 'QQQ'
    tqqq_symbol = 'TQQQ'
    shy_symbol = 'SHY'

    # Check if we have all required data
    if not all(symbol in prices for symbol in [qqq_symbol, tqqq_symbol, shy_symbol]):
        return

    # Get date index for QQQ
    if date not in data_dict[qqq_symbol].index:
        return

    date_idx = data_dict[qqq_symbol].index.get_loc(date)

    # Monthly DCA: Add investment on first trading day of each month (BEFORE checking MA requirement)
    added_investment = False
    if date_idx > 0:
        prev_date = data_dict[qqq_symbol].index[date_idx - 1]
        if date.month != prev_date.month:
            backtester.add_monthly_investment(date)
            added_investment = True
            print(f"\n{date.date()}: Monthly investment #{backtester.months_invested} of ${backtester.monthly_investment} added")
            print(f"  Total invested: ${backtester.total_invested:,.2f}, Cash available: ${backtester.cash:.2f}")

    # Need enough data to calculate moving averages - but AFTER adding monthly investment
    if date_idx < sma_long:
        # During warmup period, just buy and hold TQQQ with available cash
        tqqq_price = float(prices['TQQQ'])
        if backtester.cash > tqqq_price * 2:
            shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
            if shares_to_buy > 0:
                portfolio_val = backtester.get_total_portfolio_value(prices)
                backtester.buy('TQQQ', shares_to_buy, tqqq_price, date=date,
                             indicator="Warmup period - TQQQ accumulation", portfolio_value=portfolio_val)
                print(f"{date.date()}: Warmup - Bought {shares_to_buy} shares of TQQQ @ ${tqqq_price:.2f}")
        return

    # Calculate moving averages on QQQ
    qqq_data = data_dict[qqq_symbol].iloc[:date_idx+1]

    # Use Open price for signal (as in original strategy)
    qqq_open = float(data_dict[qqq_symbol].loc[date, 'Open'])

    # Calculate SMAs on Close prices
    ma20 = float(qqq_data['Close'].rolling(window=sma_short).mean().iloc[-1])
    ma100 = float(qqq_data['Close'].rolling(window=sma_long).mean().iloc[-1])

    # Strategy logic
    should_hold_tqqq = (ma100 < qqq_open) or (ma100 > qqq_open and ma20 < qqq_open)
    should_hold_shy = (ma100 > qqq_open) and (ma20 > qqq_open)

    # Get current positions
    tqqq_position = backtester.positions.get(tqqq_symbol, 0)
    shy_position = backtester.positions.get(shy_symbol, 0)

    # Get prices
    tqqq_price = float(prices[tqqq_symbol])
    shy_price = float(prices[shy_symbol])

    # Invest monthly deposit immediately based on current position
    if added_investment:
        if tqqq_position > 0:
            # Currently in TQQQ - buy more TQQQ with monthly deposit
            if backtester.cash > tqqq_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if shares_to_buy > 0:
                    portfolio_val = backtester.get_total_portfolio_value(prices)
                    backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price, date=date,
                                 indicator=f"Monthly DCA into TQQQ", portfolio_value=portfolio_val)
                    print(f"{date.date()}: Invested monthly deposit - Bought {shares_to_buy} shares of TQQQ @ ${tqqq_price:.2f}")
        elif shy_position > 0:
            # Currently in SHY - buy more SHY with monthly deposit
            if backtester.cash > shy_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / shy_price)
                if shares_to_buy > 0:
                    portfolio_val = backtester.get_total_portfolio_value(prices)
                    backtester.buy(shy_symbol, shares_to_buy, shy_price, date=date,
                                 indicator=f"Monthly DCA into SHY", portfolio_value=portfolio_val)
                    print(f"{date.date()}: Invested monthly deposit - Bought {shares_to_buy} shares of SHY @ ${shy_price:.2f}")

    # Position size: use 99% of total portfolio value
    position_size = 0.99

    # Execute position switches
    if should_hold_tqqq:
        # Should be in TQQQ
        if shy_position > 0:
            # Switch from SHY to TQQQ
            indicator_msg = f"QQQ MA20={ma20:.2f}, MA100={ma100:.2f}, Open={qqq_open:.2f}"
            backtester.sell(shy_symbol, shy_position, shy_price, date=date, indicator=indicator_msg)
            total_value = backtester.cash
            shares_to_buy = int((total_value * position_size) / tqqq_price)
            if shares_to_buy > 0:
                portfolio_val = backtester.get_total_portfolio_value(prices)
                backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price, date=date,
                             indicator="Switch to TQQQ (risk-on)", portfolio_value=portfolio_val)
                print(f"{date.date()}: SWITCHED to TQQQ - Bought {shares_to_buy} shares @ ${tqqq_price:.2f}")
                print(f"  Signal: MA20={ma20:.2f}, MA100={ma100:.2f}, QQQ Open={qqq_open:.2f}")
        elif tqqq_position == 0 and backtester.cash > 0:
            # Initial purchase
            total_value = backtester.cash
            shares_to_buy = int((total_value * position_size) / tqqq_price)
            if shares_to_buy > 0:
                portfolio_val = backtester.get_total_portfolio_value(prices)
                backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price, date=date,
                             indicator="Initial TQQQ position", portfolio_value=portfolio_val)
                print(f"{date.date()}: BOUGHT TQQQ - {shares_to_buy} shares @ ${tqqq_price:.2f}")

    elif should_hold_shy:
        # Should be in SHY
        if tqqq_position > 0:
            # Switch from TQQQ to SHY
            indicator_msg = f"QQQ MA20={ma20:.2f}, MA100={ma100:.2f}, Open={qqq_open:.2f}"
            backtester.sell(tqqq_symbol, tqqq_position, tqqq_price, date=date, indicator=indicator_msg)
            total_value = backtester.cash
            shares_to_buy = int((total_value * position_size) / shy_price)
            if shares_to_buy > 0:
                portfolio_val = backtester.get_total_portfolio_value(prices)
                backtester.buy(shy_symbol, shares_to_buy, shy_price, date=date,
                             indicator="Switch to SHY (safety)", portfolio_value=portfolio_val)
                print(f"{date.date()}: SWITCHED to SHY - Bought {shares_to_buy} shares @ ${shy_price:.2f}")
                print(f"  Signal: MA20={ma20:.2f}, MA100={ma100:.2f}, QQQ Open={qqq_open:.2f}")
        elif shy_position == 0 and backtester.cash > 0:
            # Initial purchase
            total_value = backtester.cash
            shares_to_buy = int((total_value * position_size) / shy_price)
            if shares_to_buy > 0:
                portfolio_val = backtester.get_total_portfolio_value(prices)
                backtester.buy(shy_symbol, shares_to_buy, shy_price, date=date,
                             indicator="Initial SHY position", portfolio_value=portfolio_val)
                print(f"{date.date()}: BOUGHT SHY - {shares_to_buy} shares @ ${shy_price:.2f}")


# Run the backtest
if __name__ == "__main__":
    print("="*70)
    print("TQQQ TACTICAL ALLOCATION STRATEGY")
    print("="*70)
    print("Strategy: 100 & 20 MA Tactical Allocation")
    print("Rules:")
    print("  - Buy TQQQ when: (100MA < QQQ) OR (100MA > QQQ AND 20MA < QQQ)")
    print("  - Hold SHY when: 100MA > QQQ AND 20MA > QQQ")
    print("  - Monthly $500 dollar-cost averaging")
    print("="*70)

    # Create tactical backtester with monthly DCA
    bt = TacticalBacktester(
        start_date="2022-06-12",
        end_date="2024-12-31",
        initial_cash=1000,
        monthly_investment=500
    )

    # Download data
    print("\nDownloading market data...")
    print("  - QQQ (NASDAQ-100 ETF)")
    print("  - TQQQ (3x leveraged NASDAQ-100)")
    print("  - SHY (1-3 Year Treasury Bond ETF)")

    qqq_data = bt.get_data('QQQ')
    tqqq_data = bt.get_data('TQQQ')
    shy_data = bt.get_data('SHY')

    if all([qqq_data is not None, tqqq_data is not None, shy_data is not None]):
        print("\nData downloaded successfully!")
        print(f"Date range: {qqq_data.index[0].date()} to {qqq_data.index[-1].date()}")

        # Combine data
        data_dict = {
            'QQQ': qqq_data,
            'TQQQ': tqqq_data,
            'SHY': shy_data
        }

        # Create strategy wrapper
        def strategy_wrapper(backtester, date, prices):
            tqqq_tactical_strategy(
                backtester, date, prices, data_dict,
                sma_short=20, sma_long=100
            )

        print("\n" + "="*70)
        print("RUNNING BACKTEST...")
        print("="*70)

        # Run strategy
        bt.run_strategy(strategy_wrapper, data_dict)

        # Get results
        results = bt.get_results()

        # Calculate comparison benchmarks
        qqq_initial = float(qqq_data.iloc[0]['Close'])
        qqq_final = float(qqq_data.iloc[-1]['Close'])
        qqq_return = ((qqq_final - qqq_initial) / qqq_initial) * 100

        tqqq_initial = float(tqqq_data.iloc[0]['Close'])
        tqqq_final = float(tqqq_data.iloc[-1]['Close'])
        tqqq_return = ((tqqq_final - tqqq_initial) / tqqq_initial) * 100

        # Calculate ROI based on total invested
        net_profit = results['Final Portfolio Value'] - bt.total_invested
        roi = (net_profit / bt.total_invested) * 100

        print("\n" + "="*70)
        print("BACKTEST RESULTS")
        print("="*70)
        print(f"Period:                  {bt.start_date} to {bt.end_date}")
        print(f"Initial Capital:         ${bt.initial_cash_only:,.2f}")
        print(f"Monthly Investment:      ${bt.monthly_investment:,.2f}")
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
        print("BENCHMARK COMPARISONS:")
        print(f"QQQ Buy & Hold:          {qqq_return:.2f}%")
        print(f"TQQQ Buy & Hold:         {tqqq_return:.2f}%")
        print(f"Strategy vs QQQ:         {roi - qqq_return:+.2f}%")
        print(f"Strategy vs TQQQ:        {roi - tqqq_return:+.2f}%")
        print("="*70)

        # Show current position
        print("\nFINAL POSITION:")
        if 'TQQQ' in bt.positions and bt.positions['TQQQ'] > 0:
            tqqq_shares = bt.positions['TQQQ']
            tqqq_value = tqqq_shares * tqqq_final
            print(f"  TQQQ: {tqqq_shares} shares @ ${tqqq_final:.2f} = ${tqqq_value:,.2f}")
        if 'SHY' in bt.positions and bt.positions['SHY'] > 0:
            shy_shares = bt.positions['SHY']
            shy_value = shy_shares * float(shy_data.iloc[-1]['Close'])
            print(f"  SHY:  {shy_shares} shares @ ${float(shy_data.iloc[-1]['Close']):.2f} = ${shy_value:,.2f}")
        print(f"  Cash: ${bt.cash:.2f}")

        # Show monthly contributions summary
        print(f"\nMonthly Contributions: {len(bt.monthly_contributions)} payments of ${bt.monthly_investment}")

        # Show trade summary
        print("\n" + "="*70)
        print("TRADE HISTORY")
        print("="*70)
        buy_trades = [t for t in bt.trades if t['action'] == 'BUY']
        sell_trades = [t for t in bt.trades if t['action'] == 'SELL']
        print(f"Total Trades: {len(bt.trades)} ({len(buy_trades)} buys, {len(sell_trades)} sells)")
        print(f"Position Switches: {len(sell_trades)}")

        if len(bt.trades) <= 50:
            print("\nAll Trades:")
            for i, trade in enumerate(bt.trades, 1):
                print(f"{i}. {trade['action']} {trade['shares']} {trade['symbol']} @ ${trade['price']:.2f}")
        else:
            print(f"\n(Showing first 10 and last 10 of {len(bt.trades)} trades)")
            for i, trade in enumerate(bt.trades[:10], 1):
                print(f"{i}. {trade['action']} {trade['shares']} {trade['symbol']} @ ${trade['price']:.2f}")
            print("...")
            for i, trade in enumerate(bt.trades[-10:], len(bt.trades)-9):
                print(f"{i}. {trade['action']} {trade['shares']} {trade['symbol']} @ ${trade['price']:.2f}")

        print("\n" + "="*70)

        # Plot results
        print("\nGenerating performance chart...")
        bt.plot_results()

    else:
        print("\nERROR: Could not download required market data.")
        print("Please check your internet connection and try again.")
