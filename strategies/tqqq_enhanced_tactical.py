"""
Enhanced TQQQ Tactical Strategy with SQQQ
3-Tier System: TQQQ (bull) / SHY (neutral) / SQQQ (bear)
Goal: Maximize returns while keeping max drawdown under -30%
"""

import pandas as pd
import numpy as np


def tqqq_enhanced_tactical_strategy(backtester, date, prices, data_dict,
                                    sma_short=20, sma_long=100,
                                    use_momentum=True, use_volatility=True,
                                    sqqq_threshold='aggressive'):
    """
    Enhanced 3-tier tactical strategy with multiple signal confirmations

    Parameters:
    - sma_short: Short moving average (default 20)
    - sma_long: Long moving average (default 100)
    - use_momentum: Use momentum confirmation
    - use_volatility: Use volatility regime filtering
    - sqqq_threshold: 'aggressive', 'moderate', or 'conservative'
    """

    qqq_symbol = 'QQQ'
    tqqq_symbol = 'TQQQ'
    shy_symbol = 'SHY'
    sqqq_symbol = 'SQQQ'

    # Get QQQ data for signals
    qqq_data = data_dict[qqq_symbol]
    date_idx = qqq_data.index.get_loc(date)

    # Handle monthly DCA first (before any returns)
    if date_idx > 0:
        prev_date = qqq_data.index[date_idx - 1]
        if date.month != prev_date.month:
            backtester.add_monthly_investment(date)

    # Need enough data for long MA
    if date_idx < sma_long:
        # During warmup, use conservative approach - buy and hold TQQQ
        tqqq_price = float(prices[tqqq_symbol])
        if backtester.cash > tqqq_price * 2:
            shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
            if shares_to_buy > 0:
                backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)
        return

    # Calculate signals
    qqq_open = float(qqq_data.loc[date, 'Open'])
    qqq_close = float(qqq_data.loc[date, 'Close'])

    # Moving averages
    qqq_closes = qqq_data['Close'][:date_idx + 1]
    ma20 = float(qqq_closes.rolling(window=sma_short).mean().iloc[-1])
    ma100 = float(qqq_closes.rolling(window=sma_long).mean().iloc[-1])

    # Additional indicators

    # 1. MA Slope (trend strength)
    ma20_slope = 0
    ma100_slope = 0
    if date_idx >= sma_short + 5:
        ma20_5days_ago = float(qqq_closes.rolling(window=sma_short).mean().iloc[-6])
        ma20_slope = (ma20 - ma20_5days_ago) / ma20_5days_ago * 100

    if date_idx >= sma_long + 5:
        ma100_5days_ago = float(qqq_closes.rolling(window=sma_long).mean().iloc[-6])
        ma100_slope = (ma100 - ma100_5days_ago) / ma100_5days_ago * 100

    # 2. Momentum (rate of change)
    momentum_10 = 0
    if use_momentum and date_idx >= 10:
        price_10days_ago = float(qqq_closes.iloc[-11])
        momentum_10 = (qqq_close - price_10days_ago) / price_10days_ago * 100

    # 3. Volatility regime (20-day volatility)
    volatility = 0
    high_volatility = False
    if use_volatility and date_idx >= 20:
        returns_20d = qqq_closes.pct_change().iloc[-20:]
        volatility = float(returns_20d.std() * np.sqrt(252) * 100)
        high_volatility = volatility > 25  # High vol regime

    # 4. Price distance from MAs
    price_vs_ma20 = (qqq_close - ma20) / ma20 * 100
    price_vs_ma100 = (qqq_close - ma100) / ma100 * 100

    # Determine position based on signals

    # BULLISH SIGNALS - TQQQ
    bullish_primary = ma100 < qqq_close  # Price above long MA
    bullish_confirm = ma20 < qqq_close   # Price above short MA
    bullish_momentum = momentum_10 > 0 if use_momentum else True
    bullish_trend = ma100_slope > -0.5   # Long MA not declining strongly

    # BEARISH SIGNALS - SQQQ
    bearish_primary = ma100 > qqq_close  # Price below long MA
    bearish_confirm = ma20 > qqq_close   # Price below short MA
    bearish_momentum = momentum_10 < -2 if use_momentum else (ma100 > qqq_close)

    # Different SQQQ thresholds
    if sqqq_threshold == 'aggressive':
        # Enter SQQQ more readily
        bearish_strong = bearish_primary and bearish_confirm and ma100_slope < 0
    elif sqqq_threshold == 'moderate':
        # Require stronger confirmation
        bearish_strong = (bearish_primary and bearish_confirm and
                         ma100_slope < -0.3 and momentum_10 < -3)
    else:  # conservative
        # Very strict requirements
        bearish_strong = (bearish_primary and bearish_confirm and
                         ma100_slope < -0.5 and momentum_10 < -5 and
                         price_vs_ma100 < -3)

    # Position logic
    should_hold_tqqq = bullish_primary and bullish_confirm and bullish_trend and bullish_momentum
    should_hold_sqqq = bearish_strong and bearish_momentum
    should_hold_shy = not should_hold_tqqq and not should_hold_sqqq

    # Get current positions
    current_tqqq = backtester.positions.get(tqqq_symbol, 0)
    current_sqqq = backtester.positions.get(sqqq_symbol, 0)
    current_shy = backtester.positions.get(shy_symbol, 0)

    # Get prices
    tqqq_price = float(prices[tqqq_symbol])
    sqqq_price = float(prices[sqqq_symbol])
    shy_price = float(prices[shy_symbol])

    # Execute position changes

    if should_hold_tqqq:
        # Switch to TQQQ if not already holding
        if current_tqqq == 0:
            # Sell SQQQ if holding
            if current_sqqq > 0:
                proceeds = backtester.sell(sqqq_symbol, current_sqqq, sqqq_price)
                print(f"{date.date()}: SWITCHED SQQQ→TQQQ")
                print(f"  Signal: MA20={ma20:.2f}, MA100={ma100:.2f}, QQQ={qqq_close:.2f}")
                print(f"  Momentum={momentum_10:.2f}%, MA100_slope={ma100_slope:.2f}%")

            # Sell SHY if holding
            if current_shy > 0:
                proceeds = backtester.sell(shy_symbol, current_shy, shy_price)
                print(f"{date.date()}: SWITCHED SHY→TQQQ")
                print(f"  Signal: MA20={ma20:.2f}, MA100={ma100:.2f}, QQQ={qqq_close:.2f}")

            # Buy TQQQ with all cash
            if backtester.cash > tqqq_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if shares_to_buy > 0:
                    backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)

    elif should_hold_sqqq:
        # Switch to SQQQ (bear market - profit from decline)
        if current_sqqq == 0:
            # Sell TQQQ if holding
            if current_tqqq > 0:
                proceeds = backtester.sell(tqqq_symbol, current_tqqq, tqqq_price)
                print(f"{date.date()}: SWITCHED TQQQ→SQQQ")
                print(f"  Signal: MA20={ma20:.2f}, MA100={ma100:.2f}, QQQ={qqq_close:.2f}")
                print(f"  Momentum={momentum_10:.2f}%, MA100_slope={ma100_slope:.2f}%")

            # Sell SHY if holding
            if current_shy > 0:
                proceeds = backtester.sell(shy_symbol, current_shy, shy_price)
                print(f"{date.date()}: SWITCHED SHY→SQQQ")
                print(f"  Signal: MA20={ma20:.2f}, MA100={ma100:.2f}, QQQ={qqq_close:.2f}")

            # Buy SQQQ with all cash
            if backtester.cash > sqqq_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / sqqq_price)
                if shares_to_buy > 0:
                    backtester.buy(sqqq_symbol, shares_to_buy, sqqq_price)

    else:  # should_hold_shy
        # Switch to SHY (neutral/uncertain)
        if current_shy == 0:
            # Sell TQQQ if holding
            if current_tqqq > 0:
                proceeds = backtester.sell(tqqq_symbol, current_tqqq, tqqq_price)
                print(f"{date.date()}: SWITCHED TQQQ→SHY")
                print(f"  Signal: MA20={ma20:.2f}, MA100={ma100:.2f}, QQQ={qqq_close:.2f}")

            # Sell SQQQ if holding
            if current_sqqq > 0:
                proceeds = backtester.sell(sqqq_symbol, current_sqqq, sqqq_price)
                print(f"{date.date()}: SWITCHED SQQQ→SHY")
                print(f"  Signal: MA20={ma20:.2f}, MA100={ma100:.2f}, QQQ={qqq_close:.2f}")

            # Buy SHY with all cash
            if backtester.cash > shy_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / shy_price)
                if shares_to_buy > 0:
                    backtester.buy(shy_symbol, shares_to_buy, shy_price)
