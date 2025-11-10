"""
Test defensive strategy variants
Focus: Reduce drawdowns through better timing, NOT SQQQ
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'strategies'))

import pandas as pd
import numpy as np
from datetime import datetime
from custom_investment_backtest import CustomInvestmentBacktester, INVESTMENT_HISTORY
from tqqq_tactical import tqqq_tactical_strategy


def create_stricter_exit_strategy(exit_speed='normal'):
    """
    Modified TQQQ tactical with stricter/earlier exits
    """
    def strategy(backtester, date, prices, data_dict, sma_short=20, sma_long=100):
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

        # Warmup
        if date_idx < sma_long:
            tqqq_price = float(prices[tqqq_symbol])
            if backtester.cash > tqqq_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if shares_to_buy > 0:
                    backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)
            return

        # Signals
        qqq_open = float(qqq_data.loc[date, 'Open'])
        qqq_close = float(qqq_data.loc[date, 'Close'])
        qqq_closes = qqq_data['Close'][:date_idx + 1]

        ma20 = float(qqq_closes.rolling(window=sma_short).mean().iloc[-1])
        ma100 = float(qqq_closes.rolling(window=sma_long).mean().iloc[-1])

        # Calculate momentum for stricter exits
        momentum_10 = 0
        if date_idx >= 10:
            price_10d_ago = float(qqq_closes.iloc[-11])
            momentum_10 = (qqq_close - price_10d_ago) / price_10d_ago * 100

        # MA slopes
        ma20_slope = 0
        if date_idx >= sma_short + 5:
            ma20_5d_ago = float(qqq_closes.rolling(window=sma_short).mean().iloc[-6])
            ma20_slope = (ma20 - ma20_5d_ago) / ma20_5d_ago * 100

        # Modified logic based on exit_speed
        if exit_speed == 'fast':
            # Exit TQQQ early if ANY weakness
            should_hold_tqqq = (
                ma100 < qqq_close and
                ma20 < qqq_close and
                momentum_10 > -1 and  # Exit on slightest negative momentum
                ma20_slope > -0.2     # Exit if MA20 starts turning down
            )
        elif exit_speed == 'moderate':
            # Exit when trend clearly weakening
            should_hold_tqqq = (
                ma100 < qqq_close and
                (ma20 < qqq_close or momentum_10 > 0)  # Allow some flexibility
            )
        else:  # normal (original)
            should_hold_tqqq = (
                (ma100 < qqq_open) or
                (ma100 > qqq_open and ma20 < qqq_open)
            )

        # Position management
        current_tqqq = backtester.positions.get(tqqq_symbol, 0)
        current_shy = backtester.positions.get(shy_symbol, 0)
        tqqq_price = float(prices[tqqq_symbol])
        shy_price = float(prices[shy_symbol])

        if should_hold_tqqq:
            if current_tqqq == 0:
                if current_shy > 0:
                    backtester.sell(shy_symbol, current_shy, shy_price)
                if backtester.cash > tqqq_price * 2:
                    shares = int((backtester.cash * 0.99) / tqqq_price)
                    if shares > 0:
                        backtester.buy(tqqq_symbol, shares, tqqq_price)
        else:
            if current_shy == 0:
                if current_tqqq > 0:
                    backtester.sell(tqqq_symbol, current_tqqq, tqqq_price)
                if backtester.cash > shy_price * 2:
                    shares = int((backtester.cash * 0.99) / shy_price)
                    if shares > 0:
                        backtester.buy(shy_symbol, shares, shy_price)

    return strategy


def test_variant(name, strategy_func, params=None):
    """Test a strategy variant"""
    print(f"\n{'='*80}")
    print(f"Testing: {name}")
    print(f"{'='*80}")

    start_date = INVESTMENT_HISTORY[0][0]
    end_date = datetime.now().strftime("%Y-%m-%d")

    bt = CustomInvestmentBacktester(start_date, end_date)
    bt.set_investment_schedule(INVESTMENT_HISTORY)

    # Download data
    qqq_data = bt.get_data('QQQ')
    tqqq_data = bt.get_data('TQQQ')
    shy_data = bt.get_data('SHY')

    if not all([qqq_data is not None, tqqq_data is not None, shy_data is not None]):
        return None

    data_dict = {'QQQ': qqq_data, 'TQQQ': tqqq_data, 'SHY': shy_data}

    def strategy_wrapper(backtester, date, prices):
        backtester.add_scheduled_investment(date)
        if params:
            strategy_func(backtester, date, prices, data_dict, **params)
        else:
            strategy_func(backtester, date, prices, data_dict, 20, 100)

    # Run with suppressed output
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        bt.run_strategy(strategy_wrapper, data_dict)

    # Results
    portfolio_values = pd.Series(bt.portfolio_value, index=bt.dates)
    final_value = portfolio_values.iloc[-1] if len(portfolio_values) > 0 else 0
    net_profit = final_value - bt.net_invested
    roi = (net_profit / bt.net_invested * 100) if bt.net_invested > 0 else 0

    daily_returns = portfolio_values.pct_change().dropna()
    sharpe_ratio = (np.sqrt(252) * daily_returns.mean() / daily_returns.std()) \
                   if len(daily_returns) > 0 and daily_returns.std() != 0 else 0

    rolling_max = portfolio_values.expanding().max()
    drawdown = (portfolio_values - rolling_max) / rolling_max
    max_drawdown = drawdown.min() * 100 if len(drawdown) > 0 else 0

    print(f"\n📊 Results:")
    print(f"  ROI: {roi:.2f}%")
    print(f"  Max Drawdown: {max_drawdown:.2f}%")
    print(f"  Sharpe Ratio: {sharpe_ratio:.2f}")
    print(f"  Final Value: ${final_value:,.2f}")
    print(f"  Trades: {len(bt.trades)}")
    print(f"\n{'✅' if max_drawdown > -30 else '❌'} Drawdown Goal: {max_drawdown:.2f}%")

    return {
        'name': name,
        'roi': roi,
        'max_drawdown': max_drawdown,
        'sharpe_ratio': sharpe_ratio,
        'final_value': final_value,
        'num_trades': len(bt.trades)
    }


def run_tests():
    print("="*80)
    print("DEFENSIVE STRATEGY OPTIMIZATION - Without SQQQ")
    print("Goal: Max drawdown < -30%, maximize returns")
    print("="*80)

    results = []

    # Original for baseline
    results.append(test_variant(
        "Original TQQQ Tactical (20/100 MA)",
        tqqq_tactical_strategy
    ))

    # Faster exits
    results.append(test_variant(
        "Fast Exit (Early weakness detection)",
        create_stricter_exit_strategy('fast')
    ))

    results.append(test_variant(
        "Moderate Exit (Balanced)",
        create_stricter_exit_strategy('moderate')
    ))

    # Different MA periods
    results.append(test_variant(
        "Slower MAs (50/200)",
        tqqq_tactical_strategy,
        {'sma_short': 50, 'sma_long': 200}
    ))

    results.append(test_variant(
        "Faster MAs (10/50)",
        tqqq_tactical_strategy,
        {'sma_short': 10, 'sma_long': 50}
    ))

    results.append(test_variant(
        "Medium MAs (30/150)",
        tqqq_tactical_strategy,
        {'sma_short': 30, 'sma_long': 150}
    ))

    # Print summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)

    df = pd.DataFrame([r for r in results if r is not None])
    df = df.sort_values('roi', ascending=False)

    print(f"\n{'Rank':<6}{'Strategy':<45}{'ROI':<12}{'Max DD':<15}{'Sharpe'}")
    print("-" * 90)

    for idx, row in df.iterrows():
        rank = df.index.get_loc(idx) + 1
        meets_dd = '✅' if row['max_drawdown'] > -30 else '❌'
        print(f"{rank:<6}{row['name'][:43]:<45}{row['roi']:>10.2f}% {row['max_drawdown']:>10.2f}% {meets_dd}  {row['sharpe_ratio']:>8.2f}")

    # Best that meets goal
    meets_goal = df[df['max_drawdown'] > -30]
    print("\n" + "="*80)
    if len(meets_goal) > 0:
        best = meets_goal.iloc[0]
        print(f"🏆 BEST (Meets -30% DD Goal):")
        print(f"  {best['name']}")
        print(f"  ROI: {best['roi']:.2f}%")
        print(f"  Max DD: {best['max_drawdown']:.2f}%")
        print(f"  Sharpe: {best['sharpe_ratio']:.2f}")
    else:
        print("⚠️  None met -30% drawdown goal")
        best_dd = df.loc[df['max_drawdown'].idxmax()]
        print(f"  Best drawdown: {best_dd['name']} ({best_dd['max_drawdown']:.2f}%)")

    return results


if __name__ == "__main__":
    run_tests()
    print("\n✅ Complete!")
