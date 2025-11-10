"""
Defensive TQQQ Tactical Strategy
Goal: Reduce drawdowns below -30% while maintaining good returns
Approach: Better timing, partial positions, trend strength filters
"""

import pandas as pd
import numpy as np


def tqqq_defensive_tactical_strategy(backtester, date, prices, data_dict,
                                     sma_short=20, sma_long=100,
                                     tqqq_allocation=1.0,
                                     use_trend_filter=True):
    """
    Defensive tactical strategy with risk controls

    Key features:
    - Trend strength filter (don't buy TQQQ in weak trends)
    - Partial TQQQ positions during uncertain periods
    - Quicker exits to SHY when trend weakens
    - Multiple confirmation signals
    """

    qqq_symbol = 'QQQ'
    tqqq_symbol = 'TQQQ'
    shy_symbol = 'SHY'

    # Get QQQ data for signals
    qqq_data = data_dict[qqq_symbol]
    date_idx = qqq_data.index.get_loc(date)

    # Handle monthly DCA first
    if date_idx > 0:
        prev_date = qqq_data.index[date_idx - 1]
        if date.month != prev_date.month:
            backtester.add_monthly_investment(date)

    # Need enough data for long MA
    if date_idx < sma_long:
        # During warmup, use conservative approach
        tqqq_price = float(prices[tqqq_symbol])
        if backtester.cash > tqqq_price * 2:
            shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
            if shares_to_buy > 0:
                backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)
        return

    # Calculate signals
    qqq_close = float(qqq_data.loc[date, 'Close'])
    qqq_closes = qqq_data['Close'][:date_idx + 1]

    # Moving averages
    ma20 = float(qqq_closes.rolling(window=sma_short).mean().iloc[-1])
    ma100 = float(qqq_closes.rolling(window=sma_long).mean().iloc[-1])

    # Additional MAs for confirmation
    ma50 = float(qqq_closes.rolling(window=50).mean().iloc[-1]) if date_idx >= 50 else ma100

    # Trend strength indicators

    # 1. MA slopes
    ma20_slope = 0
    ma100_slope = 0
    if date_idx >= sma_short + 10:
        ma20_10days_ago = float(qqq_closes.rolling(window=sma_short).mean().iloc[-11])
        ma20_slope = (ma20 - ma20_10days_ago) / ma20_10days_ago * 100

    if date_idx >= sma_long + 10:
        ma100_10days_ago = float(qqq_closes.rolling(window=sma_long).mean().iloc[-11])
        ma100_slope = (ma100 - ma100_10days_ago) / ma100_10days_ago * 100

    # 2. Price momentum
    momentum_20 = 0
    if date_idx >= 20:
        price_20days_ago = float(qqq_closes.iloc[-21])
        momentum_20 = (qqq_close - price_20days_ago) / price_20days_ago * 100

    # 3. Volatility (higher vol = more risky)
    volatility_20d = 0
    if date_idx >= 20:
        returns_20d = qqq_closes.pct_change().iloc[-20:]
        volatility_20d = float(returns_20d.std() * np.sqrt(252) * 100)

    # 4. Distance from MAs
    distance_from_ma20 = (qqq_close - ma20) / ma20 * 100
    distance_from_ma100 = (qqq_close - ma100) / ma100 * 100

    # DECISION LOGIC

    # Strong bullish: Full TQQQ position
    strong_bull = (
        ma100 < qqq_close and  # Price above long MA
        ma20 < qqq_close and   # Price above short MA
        ma100_slope > -0.5 and  # Long MA not declining
        ma20_slope > 0 and      # Short MA rising
        momentum_20 > 0         # Positive momentum
    )

    # Moderate bullish: Partial TQQQ position (50%)
    moderate_bull = (
        ma100 < qqq_close and  # Price above long MA
        ma20 < qqq_close and   # Price above short MA
        not strong_bull        # But not strong enough for full position
    )

    # Weak/uncertain: SHY
    # Go to SHY if ANY of these conditions:
    weak_or_bearish = (
        (ma100 > qqq_close) or  # Price below long MA
        (ma20 > qqq_close and momentum_20 < -2) or  # Price below short MA with negative momentum
        (volatility_20d > 30) or  # Very high volatility
        (ma100_slope < -1.0)  # Long MA declining strongly
    )

    # Get current positions
    current_tqqq = backtester.positions.get(tqqq_symbol, 0)
    current_shy = backtester.positions.get(shy_symbol, 0)

    # Get prices
    tqqq_price = float(prices[tqqq_symbol])
    shy_price = float(prices[shy_symbol])

    # Execute position changes

    if weak_or_bearish:
        # Move to SHY for protection
        if current_shy == 0:
            if current_tqqq > 0:
                backtester.sell(tqqq_symbol, current_tqqq, tqqq_price)
                print(f"{date.date()}: 🛡️ DEFENSIVE - Switched to SHY")
                print(f"  Signal: Price={qqq_close:.2f}, MA20={ma20:.2f}, MA100={ma100:.2f}")
                print(f"  Momentum={momentum_20:.2f}%, Vol={volatility_20d:.1f}%")

            if backtester.cash > shy_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / shy_price)
                if shares_to_buy > 0:
                    backtester.buy(shy_symbol, shares_to_buy, shy_price)

    elif strong_bull:
        # Full TQQQ position
        if current_tqqq == 0:
            if current_shy > 0:
                backtester.sell(shy_symbol, current_shy, shy_price)
                print(f"{date.date()}: 🚀 STRONG BULL - Full TQQQ")
                print(f"  Signal: Price={qqq_close:.2f}, MA20={ma20:.2f}, MA100={ma100:.2f}")
                print(f"  MA20_slope={ma20_slope:.2f}%, Momentum={momentum_20:.2f}%")

            if backtester.cash > tqqq_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if shares_to_buy > 0:
                    backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)

        # If already in TQQQ, check if we should go from partial to full
        elif current_tqqq > 0:
            current_value = current_tqqq * tqqq_price
            target_value = (current_value + backtester.cash) * 1.0  # 100%
            if backtester.cash / (current_value + backtester.cash) > 0.3:
                # We have significant cash, add to position
                shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if shares_to_buy > 0:
                    backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)

    elif moderate_bull:
        # Partial TQQQ position (allocate tqqq_allocation % to TQQQ, rest to SHY)
        target_tqqq_value = (backtester.cash +
                            current_tqqq * tqqq_price +
                            current_shy * shy_price) * tqqq_allocation

        current_tqqq_value = current_tqqq * tqqq_price

        # Rebalance if needed
        if abs(current_tqqq_value - target_tqqq_value) > 100:  # $100 threshold
            if current_tqqq_value < target_tqqq_value:
                # Buy more TQQQ
                if current_shy > 0:
                    # Sell some SHY
                    shy_to_sell = min(current_shy,
                                     int((target_tqqq_value - current_tqqq_value) / shy_price))
                    if shy_to_sell > 0:
                        backtester.sell(shy_symbol, shy_to_sell, shy_price)

                if backtester.cash > tqqq_price * 2:
                    shares_to_buy = int(min(backtester.cash * 0.99,
                                           target_tqqq_value - current_tqqq_value) / tqqq_price)
                    if shares_to_buy > 0:
                        backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)
                        print(f"{date.date()}: ⚖️ MODERATE BULL - Partial TQQQ ({tqqq_allocation*100:.0f}%)")

            else:
                # Reduce TQQQ, increase SHY
                tqqq_to_sell = int((current_tqqq_value - target_tqqq_value) / tqqq_price)
                if tqqq_to_sell > 0:
                    backtester.sell(tqqq_symbol, tqqq_to_sell, tqqq_price)

                if backtester.cash > shy_price * 2:
                    shares_to_buy = int((backtester.cash * 0.99) / shy_price)
                    if shares_to_buy > 0:
                        backtester.buy(shy_symbol, shares_to_buy, shy_price)
