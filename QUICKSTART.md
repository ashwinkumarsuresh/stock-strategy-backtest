# 🚀 Quick Start Guide

## Launch the Dashboard (3 steps)

```bash
# 1. Navigate to project directory
cd /Users/ashwin/Documents/Code/Stock/Quantconnect

# 2. Activate virtual environment
source venv/bin/activate

# 3. Launch dashboard
streamlit run strategy_dashboard.py
```

**Dashboard will open at**: `http://localhost:8502`

## Using the Dashboard

### Basic Workflow

1. **Select Strategies** (left sidebar)
   - TQQQ Buy & Hold
   - TQQQ Tactical
   - SPY Buy & Hold
   - SPY SMA Crossover

2. **Set Parameters** (left sidebar)
   - Initial Investment: $1,000 (default)
   - Monthly DCA: $500 (default)
   - Start Date: 3 years ago (default)
   - End Date: Today (default)

3. **Click "🚀 Run Backtest"**
   - Wait 30-60 seconds
   - Results appear automatically

4. **Explore Tabs**
   - 📈 Overview: Quick comparison
   - 💰 Performance: Detailed metrics
   - 📊 Comparative: Risk/return analysis
   - 🎯 Market Regimes: Bull/bear performance
   - ⚡ Optimization: Recommendations

## Running Individual Strategies

### TQQQ Buy & Hold
```bash
./venv/bin/python strategies/tqqq_buy_hold.py
```

### TQQQ Tactical
```bash
./venv/bin/python strategies/tqqq_tactical.py
```

### SPY Buy & Hold
```bash
./venv/bin/python strategies/simple_backtest.py
```

### SMA Crossover
```bash
./venv/bin/python strategies/sma_crossover.py
```

## Key Metrics Explained

### Return on Investment (ROI)
```
ROI = (Final Value - Total Invested) / Total Invested × 100
```
**Example**: $16,000 → $38,315 = 139.47% ROI

### Sharpe Ratio
```
Sharpe = (Return - Risk Free Rate) / Volatility
```
- **> 2.0**: Excellent ⭐⭐⭐
- **1.0 - 2.0**: Good ⭐⭐
- **< 1.0**: Poor ⭐

### Max Drawdown
```
Max Drawdown = (Lowest Valley - Previous Peak) / Previous Peak × 100
```
- Measures worst possible loss from peak
- **Lower is better** (less negative)

## Current Strategy Performance

### TQQQ Buy & Hold
- **ROI**: 139.47%
- **Sharpe**: 2.20
- **Max Drawdown**: -38.46%
- **Best for**: Bull markets, aggressive growth

### TQQQ Tactical
- **ROI**: 48.62%
- **Sharpe**: 2.11
- **Max Drawdown**: -28.39%
- **Best for**: Risk management, volatility protection

## Tips

✅ **Do:**
- Compare 2-3 strategies at once
- Adjust dates to test different periods
- Review all tabs for complete picture
- Export results for record keeping

❌ **Don't:**
- Run too many strategies simultaneously (slow)
- Use very long date ranges initially (slow downloads)
- Ignore risk metrics (drawdown matters!)

## Common Questions

**Q: Which strategy is best?**
A: Depends on your goals:
- **Max returns**: TQQQ Buy & Hold (but higher risk)
- **Risk-adjusted**: TQQQ Tactical (lower drawdown)
- **Conservative**: SPY strategies

**Q: Can I change the monthly investment?**
A: Yes! Adjust in the sidebar before running.

**Q: How often should I run backtests?**
A: Weekly or monthly to track ongoing performance.

**Q: Can I add my own strategy?**
A: Yes! See DASHBOARD_README.md for instructions.

## Keyboard Shortcuts

- `Ctrl+R`: Rerun the app
- `Ctrl+C`: Stop the dashboard (in terminal)

## Need Help?

1. Check [DASHBOARD_README.md](DASHBOARD_README.md) for detailed docs
2. Review [README.md](README.md) for project overview
3. Check strategy files for implementation details

---

**Happy backtesting!** 📊💰
