"""
Test multiple variations of enhanced TQQQ tactical strategy
Goal: Find best combination of high returns + max drawdown < -30%
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'strategies'))

import pandas as pd
import numpy as np
from datetime import datetime
from custom_investment_backtest import CustomInvestmentBacktester, INVESTMENT_HISTORY
from tqqq_enhanced_tactical import tqqq_enhanced_tactical_strategy


def test_strategy_variant(name, params, investment_history):
    """Test a single strategy variant"""

    print(f"\n{'='*80}")
    print(f"Testing: {name}")
    print(f"{'='*80}")

    start_date = investment_history[0][0]
    end_date = datetime.now().strftime("%Y-%m-%d")

    # Create backtester
    bt = CustomInvestmentBacktester(start_date, end_date)
    bt.set_investment_schedule(investment_history)

    # Download data
    qqq_data = bt.get_data('QQQ')
    tqqq_data = bt.get_data('TQQQ')
    sqqq_data = bt.get_data('SQQQ')
    shy_data = bt.get_data('SHY')

    if not all([qqq_data is not None, tqqq_data is not None,
                sqqq_data is not None, shy_data is not None]):
        print("❌ Error: Could not download required market data")
        return None

    # Prepare data dict
    data_dict = {
        'QQQ': qqq_data,
        'TQQQ': tqqq_data,
        'SQQQ': sqqq_data,
        'SHY': shy_data
    }

    # Create strategy wrapper
    def strategy_wrapper(backtester, date, prices):
        # Add scheduled investments
        backtester.add_scheduled_investment(date)

        # Run enhanced strategy with params
        tqqq_enhanced_tactical_strategy(
            backtester, date, prices, data_dict,
            sma_short=params.get('sma_short', 20),
            sma_long=params.get('sma_long', 100),
            use_momentum=params.get('use_momentum', True),
            use_volatility=params.get('use_volatility', True),
            sqqq_threshold=params.get('sqqq_threshold', 'moderate')
        )

    # Run backtest (suppress output)
    import io
    import contextlib

    with contextlib.redirect_stdout(io.StringIO()):
        bt.run_strategy(strategy_wrapper, data_dict)

    # Calculate results
    portfolio_values = pd.Series(bt.portfolio_value, index=bt.dates)
    final_value = portfolio_values.iloc[-1] if len(portfolio_values) > 0 else 0

    net_profit = final_value - bt.net_invested
    roi = (net_profit / bt.net_invested * 100) if bt.net_invested > 0 else 0

    # Risk metrics
    daily_returns = portfolio_values.pct_change().dropna()
    sharpe_ratio = (np.sqrt(252) * daily_returns.mean() / daily_returns.std()) \
                   if len(daily_returns) > 0 and daily_returns.std() != 0 else 0

    rolling_max = portfolio_values.expanding().max()
    drawdown = (portfolio_values - rolling_max) / rolling_max
    max_drawdown = drawdown.min() * 100 if len(drawdown) > 0 else 0

    # Count SQQQ positions
    sqqq_trades = [t for t in bt.trades if t['symbol'] == 'SQQQ']

    results = {
        'name': name,
        'params': params,
        'final_value': final_value,
        'roi': roi,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown,
        'num_trades': len(bt.trades),
        'sqqq_trades': len(sqqq_trades),
        'net_invested': bt.net_invested
    }

    # Print summary
    print(f"\n📊 Results:")
    print(f"  ROI: {roi:.2f}%")
    print(f"  Max Drawdown: {max_drawdown:.2f}%")
    print(f"  Sharpe Ratio: {sharpe_ratio:.2f}")
    print(f"  Total Trades: {len(bt.trades)}")
    print(f"  SQQQ Trades: {len(sqqq_trades)}")
    print(f"  Final Value: ${final_value:,.2f}")

    # Check if meets criteria
    meets_drawdown = max_drawdown > -30
    print(f"\n{'✅' if meets_drawdown else '❌'} Drawdown Goal (<-30%): {max_drawdown:.2f}%")

    return results


def run_all_tests():
    """Run all strategy variations"""

    print("="*80)
    print("ENHANCED TQQQ TACTICAL STRATEGY - OPTIMIZATION")
    print("Goal: Maximize returns while keeping max drawdown < -30%")
    print("="*80)

    # Define test variants
    variants = [
        {
            'name': 'V1: Moderate SQQQ + Momentum',
            'params': {
                'sma_short': 20,
                'sma_long': 100,
                'use_momentum': True,
                'use_volatility': True,
                'sqqq_threshold': 'moderate'
            }
        },
        {
            'name': 'V2: Conservative SQQQ + Momentum',
            'params': {
                'sma_short': 20,
                'sma_long': 100,
                'use_momentum': True,
                'use_volatility': True,
                'sqqq_threshold': 'conservative'
            }
        },
        {
            'name': 'V3: Aggressive SQQQ + Momentum',
            'params': {
                'sma_short': 20,
                'sma_long': 100,
                'use_momentum': True,
                'use_volatility': True,
                'sqqq_threshold': 'aggressive'
            }
        },
        {
            'name': 'V4: Moderate SQQQ, Faster MAs (10/50)',
            'params': {
                'sma_short': 10,
                'sma_long': 50,
                'use_momentum': True,
                'use_volatility': True,
                'sqqq_threshold': 'moderate'
            }
        },
        {
            'name': 'V5: Moderate SQQQ, Slower MAs (50/200)',
            'params': {
                'sma_short': 50,
                'sma_long': 200,
                'use_momentum': True,
                'use_volatility': True,
                'sqqq_threshold': 'moderate'
            }
        },
        {
            'name': 'V6: Conservative SQQQ, No Volatility Filter',
            'params': {
                'sma_short': 20,
                'sma_long': 100,
                'use_momentum': True,
                'use_volatility': False,
                'sqqq_threshold': 'conservative'
            }
        },
        {
            'name': 'V7: Aggressive SQQQ, Faster MAs (10/50)',
            'params': {
                'sma_short': 10,
                'sma_long': 50,
                'use_momentum': True,
                'use_volatility': True,
                'sqqq_threshold': 'aggressive'
            }
        }
    ]

    # Run all tests
    all_results = []
    for variant in variants:
        result = test_strategy_variant(variant['name'], variant['params'], INVESTMENT_HISTORY)
        if result:
            all_results.append(result)

    # Summary comparison
    print("\n" + "="*80)
    print("SUMMARY - ALL VARIANTS")
    print("="*80)

    # Create comparison table
    df = pd.DataFrame(all_results)
    df = df.sort_values('roi', ascending=False)

    print("\n📊 Ranked by ROI:")
    print(f"\n{'Rank':<6}{'Strategy':<45}{'ROI':<12}{'Max DD':<12}{'Sharpe':<10}{'Trades'}")
    print("-" * 95)

    for idx, row in df.iterrows():
        rank = df.index.get_loc(idx) + 1
        meets_dd = '✅' if row['max_drawdown'] > -30 else '❌'
        print(f"{rank:<6}{row['name'][:43]:<45}{row['roi']:>10.2f}% {row['max_drawdown']:>10.2f}% {meets_dd}  {row['sharpe_ratio']:>8.2f}  {row['num_trades']:>5}")

    # Find best strategies
    print("\n" + "="*80)
    print("BEST STRATEGIES")
    print("="*80)

    # Best overall ROI that meets drawdown goal
    meets_goal = df[df['max_drawdown'] > -30]
    if len(meets_goal) > 0:
        best = meets_goal.iloc[0]
        print(f"\n🏆 BEST - Meets Drawdown Goal (<-30%):")
        print(f"  Strategy: {best['name']}")
        print(f"  ROI: {best['roi']:.2f}%")
        print(f"  Max Drawdown: {best['max_drawdown']:.2f}%")
        print(f"  Sharpe Ratio: {best['sharpe_ratio']:.2f}")
        print(f"  Final Value: ${best['final_value']:,.2f}")
        print(f"  Trades: {best['num_trades']} (SQQQ: {best['sqqq_trades']})")
        print(f"\n  Parameters:")
        for key, val in best['params'].items():
            print(f"    {key}: {val}")
    else:
        print("\n⚠️  No strategies met the -30% drawdown goal")
        print("   Showing best drawdown strategy:")
        best_dd = df.loc[df['max_drawdown'].idxmax()]
        print(f"  Strategy: {best_dd['name']}")
        print(f"  ROI: {best_dd['roi']:.2f}%")
        print(f"  Max Drawdown: {best_dd['max_drawdown']:.2f}%")
        print(f"  Sharpe Ratio: {best_dd['sharpe_ratio']:.2f}")

    # Best Sharpe ratio
    best_sharpe = df.loc[df['sharpe_ratio'].idxmax()]
    print(f"\n📈 BEST Risk-Adjusted (Sharpe):")
    print(f"  Strategy: {best_sharpe['name']}")
    print(f"  Sharpe Ratio: {best_sharpe['sharpe_ratio']:.2f}")
    print(f"  ROI: {best_sharpe['roi']:.2f}%")
    print(f"  Max Drawdown: {best_sharpe['max_drawdown']:.2f}%")

    # Comparison with original
    print(f"\n" + "="*80)
    print("COMPARISON WITH ORIGINAL TQQQ TACTICAL")
    print("="*80)
    print(f"\nOriginal Strategy (TQQQ/SHY only):")
    print(f"  ROI: 162.05%")
    print(f"  Max Drawdown: -50.15%")
    print(f"  Sharpe Ratio: 1.47")

    if len(meets_goal) > 0:
        improvement_roi = best['roi'] - 162.05
        improvement_dd = best['max_drawdown'] - (-50.15)
        improvement_sharpe = best['sharpe_ratio'] - 1.47

        print(f"\nBest Enhanced Strategy:")
        print(f"  ROI: {best['roi']:.2f}% ({improvement_roi:+.2f}%)")
        print(f"  Max Drawdown: {best['max_drawdown']:.2f}% ({improvement_dd:+.2f}%)")
        print(f"  Sharpe Ratio: {best['sharpe_ratio']:.2f} ({improvement_sharpe:+.2f})")

    return all_results


if __name__ == "__main__":
    results = run_all_tests()
    print("\n✅ Optimization complete!")
