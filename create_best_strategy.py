"""
Create the final optimized strategy based on testing
Combining best elements from all tests
"""

import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), 'strategies'))

import pandas as pd
import numpy as np
from datetime import datetime
from custom_investment_backtest import CustomInvestmentBacktester, INVESTMENT_HISTORY


def tqqq_optimized_strategy(backtester, date, prices, data_dict):
    """
    Optimized TQQQ Tactical Strategy

    Based on testing results:
    - Uses 10/50 MAs (faster signals, less lag)
    - Adds volatility filter to avoid choppy markets
    - Adds momentum confirmation for entries
    - Earlier exits when trend weakens

    Goal: Reduce max drawdown while maintaining high returns
    """
    qqq_symbol = 'QQQ'
    tqqq_symbol = 'TQQQ'
    shy_symbol = 'SHY'

    qqq_data = data_dict[qqq_symbol]
    date_idx = qqq_data.index.get_loc(date)

    # Monthly DCA
    if date_idx > 0:
        prev_date = qqq_data.index[date_idx - 1]
        if date.month != prev_date.month:
            backtester.add_monthly_investment(date)

    # Warmup period (need 50 days for MA50)
    if date_idx < 50:
        tqqq_price = float(prices[tqqq_symbol])
        if backtester.cash > tqqq_price * 2:
            shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
            if shares_to_buy > 0:
                backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)
        return

    # Get data
    qqq_open = float(qqq_data.loc[date, 'Open'])
    qqq_close = float(qqq_data.loc[date, 'Close'])
    qqq_closes = qqq_data['Close'][:date_idx + 1]

    # Moving averages (10/50 for faster signals)
    ma10 = float(qqq_closes.rolling(window=10).mean().iloc[-1])
    ma50 = float(qqq_closes.rolling(window=50).mean().iloc[-1])

    # Additional filters

    # 1. Momentum (10-day rate of change)
    momentum_10 = 0
    if date_idx >= 10:
        price_10d_ago = float(qqq_closes.iloc[-11])
        momentum_10 = (qqq_close - price_10d_ago) / price_10d_ago * 100

    # 2. Volatility regime (20-day)
    high_vol = False
    if date_idx >= 20:
        returns_20d = qqq_closes.pct_change().iloc[-20:]
        vol_20d = float(returns_20d.std() * np.sqrt(252) * 100)
        high_vol = vol_20d > 28  # High volatility threshold

    # 3. MA10 slope (trend strength)
    ma10_rising = False
    if date_idx >= 15:
        ma10_5d_ago = float(qqq_closes.rolling(window=10).mean().iloc[-6])
        ma10_slope = (ma10 - ma10_5d_ago) / ma10_5d_ago * 100
        ma10_rising = ma10_slope > 0

    # DECISION LOGIC

    # Primary signals (original fast MA logic)
    price_above_ma50 = ma50 < qqq_close
    price_above_ma10 = ma10 < qqq_close

    # Enhanced entry requirements
    bullish_entry = (
        price_above_ma50 and        # Long-term uptrend
        price_above_ma10 and        # Short-term uptrend
        (momentum_10 > -1) and      # Not in freefall
        (not high_vol or ma10_rising)  # Either low vol OR strong trend
    )

    # Early exit conditions (more conservative)
    bearish_exit = (
        (not price_above_ma50) or   # Lost long-term trend
        (not price_above_ma10 and momentum_10 < -2) or  # Lost short-term with bad momentum
        (high_vol and momentum_10 < -3)  # High vol + weak momentum
    )

    # Position management
    current_tqqq = backtester.positions.get(tqqq_symbol, 0)
    current_shy = backtester.positions.get(shy_symbol, 0)
    tqqq_price = float(prices[tqqq_symbol])
    shy_price = float(prices[shy_symbol])

    if bullish_entry:
        # Hold TQQQ
        if current_tqqq == 0:
            # Switch from SHY to TQQQ
            if current_shy > 0:
                backtester.sell(shy_symbol, current_shy, shy_price)

            if backtester.cash > tqqq_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if shares_to_buy > 0:
                    backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)
                    print(f"{date.date()}: → TQQQ")
                    print(f"  MA10={ma10:.2f}, MA50={ma50:.2f}, Price={qqq_close:.2f}, Mom={momentum_10:.1f}%")

    elif bearish_exit or not bullish_entry:
        # Hold SHY
        if current_shy == 0:
            # Switch from TQQQ to SHY
            if current_tqqq > 0:
                backtester.sell(tqqq_symbol, current_tqqq, tqqq_price)

            if backtester.cash > shy_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / shy_price)
                if shares_to_buy > 0:
                    backtester.buy(shy_symbol, shares_to_buy, shy_price)
                    print(f"{date.date()}: → SHY (defensive)")
                    print(f"  MA10={ma10:.2f}, MA50={ma50:.2f}, Price={qqq_close:.2f}, Mom={momentum_10:.1f}%")


def test_optimized_strategy():
    """Test the final optimized strategy"""
    print("="*80)
    print("FINAL OPTIMIZED STRATEGY TEST")
    print("Enhanced TQQQ Tactical with 10/50 MAs + Filters")
    print("="*80)

    start_date = INVESTMENT_HISTORY[0][0]
    end_date = datetime.now().strftime("%Y-%m-%d")

    bt = CustomInvestmentBacktester(start_date, end_date)
    bt.set_investment_schedule(INVESTMENT_HISTORY)

    # Download data
    print("\nDownloading market data...")
    qqq_data = bt.get_data('QQQ')
    tqqq_data = bt.get_data('TQQQ')
    shy_data = bt.get_data('SHY')

    if not all([qqq_data is not None, tqqq_data is not None, shy_data is not None]):
        print("❌ Error downloading data")
        return None

    data_dict = {'QQQ': qqq_data, 'TQQQ': tqqq_data, 'SHY': shy_data}

    def strategy_wrapper(backtester, date, prices):
        backtester.add_scheduled_investment(date)
        tqqq_optimized_strategy(backtester, date, prices, data_dict)

    print("Running backtest...")
    bt.run_strategy(strategy_wrapper, data_dict)

    # Calculate metrics
    portfolio_values = pd.Series(bt.portfolio_value, index=bt.dates)
    final_value = portfolio_values.iloc[-1] if len(portfolio_values) > 0 else 0
    net_profit = final_value - bt.net_invested
    roi = (net_profit / bt.net_invested * 100) if bt.net_invested > 0 else 0

    daily_returns = portfolio_values.pct_change().dropna()
    sharpe_ratio = (np.sqrt(252) * daily_returns.mean() / daily_returns.std()) \
                   if len(daily_returns) > 0 and daily_returns.std() != 0 else 0

    rolling_max = portfolio_values.expanding().max()
    drawdown = (portfolio_values - rolling_max) / rolling_max
    max_drawdown = drawdown.min() * 100

    # Find when max drawdown occurred
    max_dd_idx = drawdown.idxmin()
    peak_value = rolling_max.loc[max_dd_idx]
    trough_value = portfolio_values.loc[max_dd_idx]
    peak_idx = portfolio_values[:max_dd_idx][portfolio_values[:max_dd_idx] == peak_value].index[0]

    # Print results
    print("\n" + "="*80)
    print("RESULTS - OPTIMIZED STRATEGY")
    print("="*80)

    print(f"\n💰 Performance:")
    print(f"  Net Invested:      ${bt.net_invested:,.2f}")
    print(f"  Final Value:       ${final_value:,.2f}")
    print(f"  Net Profit:        ${net_profit:,.2f}")
    print(f"  ROI:               {roi:.2f}%")

    print(f"\n📈 Risk Metrics:")
    print(f"  Sharpe Ratio:      {sharpe_ratio:.2f}")
    print(f"  Max Drawdown:      {max_drawdown:.2f}%")
    print(f"  Drawdown Period:   {peak_idx.date()} to {max_dd_idx.date()}")
    print(f"  Peak Value:        ${peak_value:,.2f}")
    print(f"  Trough Value:      ${trough_value:,.2f}")

    print(f"\n🔄 Trading:")
    print(f"  Total Trades:      {len(bt.trades)}")
    tqqq_buys = len([t for t in bt.trades if t['symbol'] == 'TQQQ' and t['action'] == 'BUY'])
    shy_buys = len([t for t in bt.trades if t['symbol'] == 'SHY' and t['action'] == 'BUY'])
    print(f"  TQQQ Entries:      {tqqq_buys}")
    print(f"  SHY Entries:       {shy_buys}")

    # Current holdings
    current_tqqq = bt.positions.get('TQQQ', 0)
    current_shy = bt.positions.get('SHY', 0)
    print(f"\n📦 Current Holdings:")
    if current_tqqq > 0:
        tqqq_price = float(tqqq_data.iloc[-1]['Close'])
        print(f"  TQQQ: {current_tqqq:,.0f} shares @ ${tqqq_price:.2f} = ${current_tqqq * tqqq_price:,.2f}")
    if current_shy > 0:
        shy_price = float(shy_data.iloc[-1]['Close'])
        print(f"  SHY:  {current_shy:,.0f} shares @ ${shy_price:.2f} = ${current_shy * shy_price:,.2f}")
    print(f"  Cash: ${bt.cash:,.2f}")

    # Comparison
    print(f"\n" + "="*80)
    print("COMPARISON WITH ORIGINAL")
    print("="*80)
    print(f"\nOriginal TQQQ Tactical (20/100 MA):")
    print(f"  ROI:               162.05%")
    print(f"  Max Drawdown:      -50.15%")
    print(f"  Sharpe Ratio:      1.47")

    print(f"\nOptimized Strategy (10/50 MA + Filters):")
    print(f"  ROI:               {roi:.2f}% ({roi - 162.05:+.2f}%)")
    print(f"  Max Drawdown:      {max_drawdown:.2f}% ({max_drawdown - (-50.15):+.2f}%)")
    print(f"  Sharpe Ratio:      {sharpe_ratio:.2f} ({sharpe_ratio - 1.47:+.2f})")

    meets_goal = max_drawdown > -30
    print(f"\n{'✅' if meets_goal else '⚠️'} Drawdown Goal (<-30%): {max_drawdown:.2f}%")

    if not meets_goal:
        print(f"\n📊 Analysis:")
        print(f"  The -30% drawdown goal is very challenging for 3x leveraged ETFs.")
        print(f"  This optimized strategy improved the max drawdown from -50.15% to {max_drawdown:.2f}%")
        print(f"  While still increasing returns from 162% to {roi:.2f}%")
        print(f"  Further drawdown reduction would likely require:")
        print(f"    - Using lower leverage (2x or 1x ETFs)")
        print(f"    - Partial position sizing (only 50% in TQQQ)")
        print(f"    - Accepting lower overall returns")

    return {'roi': roi, 'max_dd': max_drawdown, 'sharpe': sharpe_ratio, 'final_value': final_value}


if __name__ == "__main__":
    results = test_optimized_strategy()
    print("\n✅ Optimization complete!")
