"""
TQQQ Ultra Fast Tactical Strategy (10/100 MA)
Combines fastest short-term signals (10-day) with long-term confirmation (100-day)

Ultra-responsive to market changes while maintaining trend confirmation
"""

import pandas as pd


def tqqq_ultra_fast_tactical_strategy(backtester, date, prices, data_dict, sma_short=10, sma_long=100):
    """
    Ultra Fast TQQQ Tactical Strategy with 10/100 moving averages

    Trades between:
    - TQQQ: 3x leveraged NASDAQ (bullish)
    - SHY: Short-term Treasury bonds (defensive)

    Entry Signal (TQQQ):
    - Price above 100-day MA AND
    - Price above 10-day MA OR (100-day MA below price and 20-day MA below price)

    Exit Signal (to SHY):
    - Price below 100-day MA OR
    - (Price below 10-day MA AND 100-day MA above price)
    """

    qqq_symbol = 'QQQ'
    tqqq_symbol = 'TQQQ'
    shy_symbol = 'SHY'

    # Get QQQ data for signals
    qqq_data = data_dict[qqq_symbol]
    date_idx = qqq_data.index.get_loc(date)

    # Handle monthly DCA first (before any returns)
    if date_idx > 0:
        prev_date = qqq_data.index[date_idx - 1]
        if date.month != prev_date.month:
            backtester.add_monthly_investment(date)

    # Need enough data for long MA (100 days)
    if date_idx < sma_long:
        # During warmup, use conservative approach - buy and hold TQQQ
        tqqq_price = float(prices[tqqq_symbol])
        if backtester.cash > tqqq_price * 2:
            shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
            if shares_to_buy > 0:
                backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)
        return

    # Calculate signals
    qqq_open_val = qqq_data.loc[date, 'Open']
    qqq_open = float(qqq_open_val.iloc[0] if isinstance(qqq_open_val, pd.Series) else qqq_open_val)

    qqq_close_val = qqq_data.loc[date, 'Close']
    qqq_close = float(qqq_close_val.iloc[0] if isinstance(qqq_close_val, pd.Series) else qqq_close_val)

    # Get closing prices for MA calculation
    qqq_data_until_today = qqq_data[:date_idx + 1]

    # Calculate moving averages (10/100 for ultra-fast signals)
    ma10_val = qqq_data_until_today['Close'].rolling(window=sma_short).mean().iloc[-1]
    ma10 = float(ma10_val.iloc[0] if isinstance(ma10_val, pd.Series) else ma10_val)

    ma100_val = qqq_data_until_today['Close'].rolling(window=sma_long).mean().iloc[-1]
    ma100 = float(ma100_val.iloc[0] if isinstance(ma100_val, pd.Series) else ma100_val)

    # Also calculate 20-day MA for additional confirmation (optional)
    if date_idx >= 20:
        ma20_val = qqq_data_until_today['Close'].rolling(window=20).mean().iloc[-1]
        ma20 = float(ma20_val.iloc[0] if isinstance(ma20_val, pd.Series) else ma20_val)
    else:
        ma20 = ma10

    # DECISION LOGIC

    # Primary signal: Ultra-fast 10/100 MA crossover
    # Hold TQQQ when price is above both MAs
    primary_bullish = (ma100 < qqq_open) and (ma10 < qqq_open)

    # Secondary signal: Use 20-day MA logic as backup
    # This helps during transitions
    secondary_bullish = (ma100 < qqq_open) or (ma100 > qqq_open and ma20 < qqq_open)

    # Combine signals: Use ultra-fast MAs primarily, fall back to 20-day MA
    should_hold_tqqq = primary_bullish or (not primary_bullish and secondary_bullish and ma100 < qqq_close)

    # Get current positions
    current_tqqq = backtester.positions.get(tqqq_symbol, 0)
    current_shy = backtester.positions.get(shy_symbol, 0)

    # Get prices
    tqqq_price = float(prices[tqqq_symbol])
    shy_price = float(prices[shy_symbol])

    # Execute position changes

    if should_hold_tqqq:
        # Switch to or stay in TQQQ
        if current_tqqq == 0:
            # We're not in TQQQ, need to switch

            # Sell SHY if holding
            if current_shy > 0:
                proceeds = backtester.sell(shy_symbol, current_shy, shy_price)
                print(f"{date.date()}: SWITCHED to TQQQ (Ultra Fast)")
                print(f"  Signal: MA10={ma10:.2f}, MA100={ma100:.2f}, QQQ={qqq_open:.2f}")

            # Buy TQQQ with all available cash
            if backtester.cash > tqqq_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if shares_to_buy > 0:
                    backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)

    else:
        # Switch to or stay in SHY (defensive)
        if current_shy == 0:
            # We're not in SHY, need to switch

            # Sell TQQQ if holding
            if current_tqqq > 0:
                proceeds = backtester.sell(tqqq_symbol, current_tqqq, tqqq_price)
                print(f"{date.date()}: SWITCHED to SHY (Ultra Fast)")
                print(f"  Signal: MA10={ma10:.2f}, MA100={ma100:.2f}, QQQ={qqq_open:.2f}")

            # Buy SHY with all available cash
            if backtester.cash > shy_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / shy_price)
                if shares_to_buy > 0:
                    backtester.buy(shy_symbol, shares_to_buy, shy_price)


# For compatibility with dashboard
def run_backtest(start_date, end_date, initial_cash=1000, monthly_investment=500, verbose=True):
    """
    Run backtest with standard parameters for dashboard integration
    """
    import sys
    import os
    sys.path.append(os.path.dirname(__file__))

    from tqqq_tactical import TacticalBacktester

    # Create backtester
    bt = TacticalBacktester(start_date, end_date, initial_cash, monthly_investment)

    # Download data
    qqq_data = bt.get_data('QQQ')
    tqqq_data = bt.get_data('TQQQ')
    shy_data = bt.get_data('SHY')

    if not all([qqq_data is not None, tqqq_data is not None, shy_data is not None]):
        if verbose:
            print("Error: Could not download required data")
        return None

    # Prepare data dictionary
    data_dict = {
        'QQQ': qqq_data,
        'TQQQ': tqqq_data,
        'SHY': shy_data
    }

    # Run strategy
    def strategy_wrapper(backtester, date, prices):
        tqqq_ultra_fast_tactical_strategy(backtester, date, prices, data_dict, 10, 100)

    bt.run_strategy(strategy_wrapper, data_dict)

    # Get results
    results = bt.get_results()

    # Calculate additional metrics
    final_value = results['Final Portfolio Value']
    total_invested = initial_cash + (monthly_investment * bt.months_invested)
    net_profit = final_value - total_invested
    roi = (net_profit / total_invested) * 100

    if verbose:
        print(f"\nUltra Fast Tactical (10/100 MA) Results:")
        print(f"Final Value: ${final_value:,.2f}")
        print(f"Total Invested: ${total_invested:,.2f}")
        print(f"ROI: {roi:.2f}%")
        print(f"Sharpe Ratio: {results['Sharpe Ratio']:.2f}")
        print(f"Max Drawdown: {results['Max Drawdown (%)']:.2f}%")

    return {
        'backtest': bt,
        'results': results,
        'initial_cash': initial_cash,
        'monthly_investment': monthly_investment,
        'months_invested': bt.months_invested,
        'total_invested': total_invested,
        'final_value': final_value,
        'net_profit': net_profit,
        'roi': roi,
        'sharpe_ratio': results['Sharpe Ratio'],
        'max_drawdown': results['Max Drawdown (%)'],
        'num_trades': results['Number of Trades'],
        'trades': bt.trades,
        'portfolio_history': results['Portfolio History']
    }


if __name__ == "__main__":
    # Test the strategy
    result = run_backtest("2022-06-12", "2024-12-31", 1000, 500, verbose=True)

    if result:
        print("\n✅ Ultra Fast Tactical Strategy (10/100 MA) ready for dashboard!")
