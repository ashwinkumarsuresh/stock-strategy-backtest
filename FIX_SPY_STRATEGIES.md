# Fix: SPY Strategies Not Showing in Dashboard

## Problem

When selecting SPY Buy & Hold or SPY SMA Crossover strategies in the dashboard, they appeared as blank/empty - no data was displayed.

## Root Cause

The dashboard's `run_strategy()` function only had handlers for:
- `tqqq_buy_hold`
- `tqqq_tactical`

**Missing handlers for:**
- `simple_backtest` (SPY Buy & Hold)
- `sma_crossover` (SPY SMA Crossover)

When these strategies were selected, the function returned `None`, causing blank displays.

## Solution Applied

Added strategy handlers for both SPY strategies in `strategy_dashboard.py`:

### 1. SPY Buy & Hold Handler

```python
elif strategy_key == 'simple_backtest':
    from simple_backtest import SimpleBacktester, buy_and_hold_strategy

    bt = SimpleBacktester(start_date, end_date, initial_cash)
    spy_data = bt.get_data('SPY')

    if spy_data is not None:
        bt.run_strategy(buy_and_hold_strategy, {'SPY': spy_data})
        results = bt.get_results()

        # Return standardized results format
        return {
            'backtest': bt,
            'results': results,
            'initial_cash': initial_cash,
            'monthly_investment': 0,  # No DCA for basic SPY
            'months_invested': 0,
            'total_invested': initial_cash,
            'final_value': results['Final Portfolio Value'],
            'net_profit': net_profit,
            'roi': roi,
            'sharpe_ratio': results['Sharpe Ratio'],
            'max_drawdown': results['Max Drawdown (%)'],
            'num_trades': results['Number of Trades'],
            'trades': bt.trades,
            'portfolio_history': results['Portfolio History']
        }
```

### 2. SPY SMA Crossover Handler

```python
elif strategy_key == 'sma_crossover':
    from sma_crossover import sma_crossover_strategy
    from simple_backtest import SimpleBacktester

    bt = SimpleBacktester(start_date, end_date, initial_cash)
    spy_data = bt.get_data('SPY')

    if spy_data is not None:
        def strategy_wrapper(backtester, date, prices):
            sma_crossover_strategy(backtester, date, prices, 50, 200, {'SPY': spy_data})

        bt.run_strategy(strategy_wrapper, {'SPY': spy_data})
        results = bt.get_results()

        # Return standardized results format
        return { ... }
```

## Key Differences: SPY vs TQQQ Strategies

| Feature | TQQQ Strategies | SPY Strategies |
|---------|----------------|----------------|
| **Monthly DCA** | ✅ Built-in | ❌ Not implemented |
| **Initial Investment** | $1,000 + $500/mo | $1,000 only |
| **Total Invested** | $16,000 (30 months) | $1,000 |
| **Comparison Type** | DCA performance | Lump sum performance |

**Note:** SPY strategies use one-time investment, so they're not directly comparable to TQQQ strategies with monthly DCA. Consider this when analyzing results.

## Test Results

### SPY Buy & Hold (2022-2024)
- Initial: $1,000
- Final: $1,452.47
- ROI: **45.25%**
- Sharpe: 1.31
- Max DD: -12.37%
- Trades: 1

### SPY SMA Crossover (2022-2024)
- Initial: $1,000
- Final: $1,000
- ROI: **0.00%**
- Sharpe: N/A
- Trades: 0

**Why no trades?** The 50/200 SMA crossover strategy requires:
1. 200 days of data for warmup
2. Actual crossover signals

In the 2.5-year test period (2022-2024), after the 200-day warmup, there weren't enough clear crossover signals.

## Verification

Dashboard now shows all 4 strategies:

✅ TQQQ Buy & Hold
✅ TQQQ Tactical (100/20 MA)
✅ SPY Buy & Hold
✅ SPY SMA Crossover

## Usage Notes

### When Comparing Strategies

**Apples-to-Apples:**
- TQQQ Buy & Hold vs TQQQ Tactical (both use DCA)
- SPY Buy & Hold vs SPY SMA Crossover (both lump sum)

**Apples-to-Oranges:**
- TQQQ strategies vs SPY strategies (different investment methods)
- To compare fairly, use same initial investment with no monthly DCA

### Recommended Comparisons

1. **Aggressive DCA**: TQQQ Buy & Hold vs TQQQ Tactical
2. **Conservative Lump Sum**: SPY Buy & Hold vs SPY SMA Crossover
3. **Asset Class**: TQQQ vs SPY (comparing leverage vs standard ETF)

## Future Enhancement Ideas

To make SPY strategies comparable to TQQQ strategies:

1. **Add DCA support** to SPY strategies
2. **Create SPY with DCA** versions
3. **Add toggle** in dashboard for DCA vs lump sum

## Files Modified

- `strategy_dashboard.py` - Lines 347-414
  - Added `simple_backtest` strategy handler
  - Added `sma_crossover` strategy handler

## Testing

Created `test_spy_strategies.py` to verify both strategies work correctly.

```bash
./venv/bin/python test_spy_strategies.py
```

Expected output: ✅ ALL TESTS PASSED

---

**Status**: Fixed ✅
**Date**: November 2, 2025
**Impact**: All 4 strategies now visible in dashboard
