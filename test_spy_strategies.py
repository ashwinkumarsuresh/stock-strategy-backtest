"""
Quick test to verify SPY strategies work in dashboard format
"""

import sys
sys.path.append('strategies')

from simple_backtest import SimpleBacktester, buy_and_hold_strategy
from sma_crossover import sma_crossover_strategy

def test_spy_buy_hold():
    """Test SPY Buy & Hold"""
    print("="*60)
    print("Testing SPY Buy & Hold Strategy")
    print("="*60)

    bt = SimpleBacktester("2022-06-12", "2024-12-31", 1000)
    spy_data = bt.get_data('SPY')

    if spy_data is not None:
        bt.run_strategy(buy_and_hold_strategy, {'SPY': spy_data})
        results = bt.get_results()

        print(f"\nInitial Cash: ${1000:,.2f}")
        print(f"Final Value: ${results['Final Portfolio Value']:,.2f}")
        print(f"ROI: {((results['Final Portfolio Value'] - 1000) / 1000 * 100):.2f}%")
        print(f"Sharpe Ratio: {results['Sharpe Ratio']:.2f}")
        print(f"Max Drawdown: {results['Max Drawdown (%)']:.2f}%")
        print(f"Trades: {results['Number of Trades']}")
        print("\n✅ SPY Buy & Hold working!")
        return True
    else:
        print("❌ Failed to download SPY data")
        return False


def test_spy_sma_crossover():
    """Test SPY SMA Crossover"""
    print("\n" + "="*60)
    print("Testing SPY SMA Crossover Strategy")
    print("="*60)

    bt = SimpleBacktester("2022-06-12", "2024-12-31", 1000)
    spy_data = bt.get_data('SPY')

    if spy_data is not None:
        def strategy_wrapper(backtester, date, prices):
            sma_crossover_strategy(backtester, date, prices, 50, 200, {'SPY': spy_data})

        bt.run_strategy(strategy_wrapper, {'SPY': spy_data})
        results = bt.get_results()

        print(f"\nInitial Cash: ${1000:,.2f}")
        print(f"Final Value: ${results['Final Portfolio Value']:,.2f}")
        print(f"ROI: {((results['Final Portfolio Value'] - 1000) / 1000 * 100):.2f}%")
        print(f"Sharpe Ratio: {results['Sharpe Ratio']:.2f}")
        print(f"Max Drawdown: {results['Max Drawdown (%)']:.2f}%")
        print(f"Trades: {results['Number of Trades']}")
        print("\n✅ SPY SMA Crossover working!")
        return True
    else:
        print("❌ Failed to download SPY data")
        return False


if __name__ == "__main__":
    success1 = test_spy_buy_hold()
    success2 = test_spy_sma_crossover()

    print("\n" + "="*60)
    if success1 and success2:
        print("✅ ALL TESTS PASSED - SPY strategies ready for dashboard!")
    else:
        print("❌ Some tests failed")
    print("="*60)
