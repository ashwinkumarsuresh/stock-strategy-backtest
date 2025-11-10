"""
Test TQQQ Fast Tactical (10/50 MA) with your actual investment history
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'strategies'))

import pandas as pd
import numpy as np
from datetime import datetime
from custom_investment_backtest import CustomInvestmentBacktester, INVESTMENT_HISTORY
from tqqq_fast_tactical import tqqq_fast_tactical_strategy


def run_fast_tactical_custom():
    """Run fast tactical strategy with custom investment schedule"""

    print("="*80)
    print("CUSTOM INVESTMENT HISTORY BACKTEST")
    print("TQQQ Fast Tactical Strategy (10/50 MA)")
    print("="*80)

    start_date = INVESTMENT_HISTORY[0][0]
    end_date = datetime.now().strftime("%Y-%m-%d")

    print(f"\nAnalyzing period: {start_date} to {end_date}")
    print(f"Total investments in schedule: {len(INVESTMENT_HISTORY)}")

    # Calculate totals from schedule
    deposits = sum(amt for _, amt in INVESTMENT_HISTORY if amt > 0)
    withdrawals = sum(abs(amt) for _, amt in INVESTMENT_HISTORY if amt < 0)
    net = deposits - withdrawals

    print(f"\nInvestment Summary:")
    print(f"  Total Deposits:    ${deposits:,.2f}")
    print(f"  Total Withdrawals: ${withdrawals:,.2f}")
    print(f"  Net Invested:      ${net:,.2f}")

    # Create custom backtester
    bt = CustomInvestmentBacktester(start_date, end_date)
    bt.set_investment_schedule(INVESTMENT_HISTORY)

    # Download market data
    print("\n" + "="*80)
    print("Downloading market data...")
    print("="*80)

    qqq_data = bt.get_data('QQQ')
    tqqq_data = bt.get_data('TQQQ')
    shy_data = bt.get_data('SHY')

    if not all([qqq_data is not None, tqqq_data is not None, shy_data is not None]):
        print("❌ Error: Could not download required market data")
        return None

    print(f"✓ QQQ:  {len(qqq_data)} days")
    print(f"✓ TQQQ: {len(tqqq_data)} days")
    print(f"✓ SHY:  {len(shy_data)} days")

    # Prepare data
    data_dict = {
        'QQQ': qqq_data,
        'TQQQ': tqqq_data,
        'SHY': shy_data
    }

    # Create strategy wrapper with investment schedule integration
    def custom_fast_tactical_strategy(backtester, date, prices):
        # First, check for scheduled investments
        backtester.add_scheduled_investment(date)

        # Then run the fast tactical strategy (10/50 MA)
        tqqq_fast_tactical_strategy(backtester, date, prices, data_dict, 10, 50)

    print("\n" + "="*80)
    print("Running TQQQ Fast Tactical Strategy (10/50 MA) with your investment schedule...")
    print("="*80)
    print()

    # Run the backtest
    bt.run_strategy(custom_fast_tactical_strategy, data_dict)

    # Get results - use custom calculation since initial_cash is 0
    portfolio_values = pd.Series(bt.portfolio_value, index=bt.dates)
    final_value = portfolio_values.iloc[-1] if len(portfolio_values) > 0 else 0

    # Calculate returns based on net invested
    net_profit = final_value - bt.net_invested
    roi = (net_profit / bt.net_invested * 100) if bt.net_invested > 0 else 0

    # Calculate other metrics
    daily_returns = portfolio_values.pct_change().dropna()

    # Sharpe ratio
    sharpe_ratio = (np.sqrt(252) * daily_returns.mean() / daily_returns.std()) if len(daily_returns) > 0 and daily_returns.std() != 0 else 0

    # Max drawdown
    rolling_max = portfolio_values.expanding().max()
    drawdown = (portfolio_values - rolling_max) / rolling_max
    max_drawdown = drawdown.min() * 100 if len(drawdown) > 0 else 0

    # Find when max drawdown occurred
    max_dd_idx = drawdown.idxmin()
    peak_value = rolling_max.loc[max_dd_idx]
    trough_value = portfolio_values.loc[max_dd_idx]
    peak_idx = portfolio_values[:max_dd_idx][portfolio_values[:max_dd_idx] == peak_value].index[0]

    # Create results dict
    results = {
        'Final Portfolio Value': final_value,
        'Sharpe Ratio': sharpe_ratio,
        'Max Drawdown (%)': max_drawdown,
        'Number of Trades': len(bt.trades),
        'Portfolio History': portfolio_values
    }

    # Print detailed results
    print("\n" + "="*80)
    print("RESULTS - FAST TACTICAL (10/50 MA)")
    print("="*80)

    print("\n📊 Investment Activity:")
    print(f"  Total Deposits:      ${bt.total_invested:,.2f}")
    print(f"  Total Withdrawals:   ${bt.total_withdrawn:,.2f}")
    print(f"  Net Capital:         ${bt.net_invested:,.2f}")

    print("\n💰 Portfolio Performance:")
    print(f"  Final Portfolio Value: ${final_value:,.2f}")
    print(f"  Net Profit/Loss:       ${net_profit:,.2f}")
    print(f"  Return on Investment:  {roi:.2f}%")

    print("\n📈 Risk Metrics:")
    print(f"  Sharpe Ratio:        {results['Sharpe Ratio']:.2f}")
    print(f"  Max Drawdown:        {results['Max Drawdown (%)']:.2f}%")
    print(f"  Drawdown Period:     {peak_idx.date()} to {max_dd_idx.date()}")
    print(f"  Peak Value:          ${peak_value:,.2f}")
    print(f"  Trough Value:        ${trough_value:,.2f}")

    print("\n🔄 Trading Activity:")
    print(f"  Total Trades:        {results['Number of Trades']}")

    buy_trades = [t for t in bt.trades if t['action'] == 'BUY']
    sell_trades = [t for t in bt.trades if t['action'] == 'SELL']
    print(f"  Buy Orders:          {len(buy_trades)}")
    print(f"  Sell Orders:         {len(sell_trades)}")

    # Current holdings
    print("\n📦 Current Holdings:")
    if 'TQQQ' in bt.positions and bt.positions['TQQQ'] > 0:
        tqqq_shares = bt.positions['TQQQ']
        tqqq_price = float(tqqq_data.iloc[-1]['Close'])
        tqqq_value = tqqq_shares * tqqq_price
        print(f"  TQQQ: {tqqq_shares:,.0f} shares @ ${tqqq_price:.2f} = ${tqqq_value:,.2f}")

    if 'SHY' in bt.positions and bt.positions['SHY'] > 0:
        shy_shares = bt.positions['SHY']
        shy_price = float(shy_data.iloc[-1]['Close'])
        shy_value = shy_shares * shy_price
        print(f"  SHY:  {shy_shares:,.0f} shares @ ${shy_price:.2f} = ${shy_value:,.2f}")

    print(f"  Cash: ${bt.cash:,.2f}")

    # Comparison with original
    print("\n" + "="*80)
    print("COMPARISON WITH ORIGINAL TQQQ TACTICAL")
    print("="*80)

    print(f"\nOriginal TQQQ Tactical (20/100 MA):")
    print(f"  Net Invested:      $39,430")
    print(f"  Final Value:       $103,326")
    print(f"  ROI:               162.05%")
    print(f"  Max Drawdown:      -50.15%")
    print(f"  Sharpe Ratio:      1.47")

    print(f"\nFast Tactical (10/50 MA):")
    print(f"  Net Invested:      ${bt.net_invested:,.2f}")
    print(f"  Final Value:       ${final_value:,.2f}")
    print(f"  ROI:               {roi:.2f}% ({roi - 162.05:+.2f}%)")
    print(f"  Max Drawdown:      {max_drawdown:.2f}% ({max_drawdown - (-50.15):+.2f}%)")
    print(f"  Sharpe Ratio:      {sharpe_ratio:.2f} ({sharpe_ratio - 1.47:+.2f})")

    # Key insights
    print("\n💡 Key Insights:")

    if roi > 162.05:
        print(f"  ✅ Fast Tactical OUTPERFORMED original by {roi - 162.05:.2f}%")
    else:
        print(f"  ⚠️  Fast Tactical UNDERPERFORMED original by {162.05 - roi:.2f}%")

    if max_drawdown > -50.15:
        improvement = -50.15 - max_drawdown
        print(f"  ✅ Max drawdown IMPROVED by {improvement:.2f}% (less severe)")
    else:
        print(f"  ⚠️  Max drawdown WORSE by {abs(-50.15 - max_drawdown):.2f}%")

    if sharpe_ratio > 1.47:
        print(f"  ✅ Better risk-adjusted returns (Sharpe {sharpe_ratio:.2f} vs 1.47)")
    else:
        print(f"  ⚠️  Lower risk-adjusted returns (Sharpe {sharpe_ratio:.2f} vs 1.47)")

    meets_dd_goal = max_drawdown > -30
    print(f"\n{'✅' if meets_dd_goal else '⚠️'} Drawdown Goal (<-30%): {max_drawdown:.2f}%")

    print("\n" + "="*80)

    return {
        'backtester': bt,
        'results': results,
        'final_value': final_value,
        'net_invested': bt.net_invested,
        'roi': roi,
        'sharpe': sharpe_ratio,
        'max_dd': max_drawdown
    }


if __name__ == "__main__":
    result = run_fast_tactical_custom()

    if result:
        print("\n✅ Backtest completed successfully!")
        print(f"\n💵 Bottom Line: Your ${result['net_invested']:,.2f} investment")
        print(f"   would be worth ${result['final_value']:,.2f} today")
        print(f"   for a {result['roi']:.2f}% return!")
        print(f"   (Max Drawdown: {result['max_dd']:.2f}%, Sharpe: {result['sharpe']:.2f})")
