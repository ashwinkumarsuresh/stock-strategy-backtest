# 📊 Strategy Performance Dashboard

A comprehensive, financially-savvy dashboard for comparing and analyzing trading strategies with detailed performance metrics, risk analysis, and market regime identification.

## 🚀 Quick Start

### Launch the Dashboard

```bash
# Activate virtual environment
source venv/bin/activate

# Launch dashboard
streamlit run strategy_dashboard.py
```

The dashboard will open in your browser at `http://localhost:8502`

## 📋 Features

### 1. **Multi-Strategy Comparison**
- Auto-discovers all strategies in the `strategies/` folder
- Compare multiple strategies side-by-side
- Run with same or different parameters

### 2. **Comprehensive Financial Metrics**

#### Returns Analysis
- Total Return (%)
- Annualized Return (%)
- Monthly/Yearly breakdowns
- Rolling performance windows

#### Risk Metrics
- **Sharpe Ratio**: Risk-adjusted returns (risk-free rate = 2%)
- **Sortino Ratio**: Downside deviation adjusted returns
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Calmar Ratio**: Return / Max Drawdown
- **Volatility**: Annualized standard deviation
- **Value at Risk (VaR 95%)**: 95th percentile loss

#### Trade Statistics
- Total number of trades
- Win rate percentage
- Average win/loss amounts
- Profit factor

### 3. **Interactive Visualizations**

#### Overview Tab
- High-level metrics cards for each strategy
- Combined equity curves on single chart
- Real-time performance comparison

#### Performance Metrics Tab
- Detailed comparison table
- Monthly returns heatmap
- Color-coded performance indicators

#### Comparative Analysis Tab
- **Risk vs Return Scatter Plot**: Bubble size represents Sharpe Ratio
- **Rolling Performance**: 6-month rolling returns and Sharpe ratios
- Strategy correlation analysis

#### Market Regimes Tab
- **Bull/Bear Market Identification**: Based on SPY 200-day MA
- **Performance by Regime**: How each strategy performs in different market conditions
- Regime period visualization

#### Optimization Tab
- Parameter optimization suggestions
- Performance improvement recommendations
- Risk management insights

### 4. **Flexible Parameters**

Adjustable inputs:
- **Initial Investment**: Starting capital amount
- **Monthly DCA**: Dollar-cost averaging amount
- **Start Date**: Beginning of backtest period
- **End Date**: Latest date (defaults to today)

### 5. **Export Functionality**

Save results in multiple formats:
- JSON (structured data)
- CSV (spreadsheet compatible)
- Excel (formatted reports)

## 📈 Available Strategies

### 1. TQQQ Buy & Hold
**Description**: Simple buy and hold TQQQ with monthly DCA

**Performance** (2022-06-12 to 2024-12-31):
- ROI: **139.47%**
- Sharpe Ratio: **2.20**
- Max Drawdown: **-38.46%**

**Best for**: Bull market conditions, long-term growth

### 2. TQQQ Tactical (100/20 MA)
**Description**: Tactical allocation between TQQQ and SHY based on QQQ moving averages

**Performance** (2022-06-12 to 2024-12-31):
- ROI: **48.62%**
- Sharpe Ratio: **2.11**
- Max Drawdown: **-28.39%**

**Best for**: Risk-adjusted returns, bear market protection

### 3. SPY Buy & Hold
**Description**: Classic S&P 500 buy and hold

**Best for**: Long-term passive investing, benchmarking

### 4. SPY SMA Crossover
**Description**: Golden cross / death cross strategy on SPY

**Best for**: Trend following, active management

## 🎯 How to Use

### Running a Comparison

1. **Select Strategies**: Choose one or more strategies from the sidebar
2. **Set Parameters**: Adjust initial investment, monthly DCA, and date range
3. **Click "Run Backtest"**: Execute the backtest (may take 30-60 seconds)
4. **Explore Results**: Navigate through tabs for different analyses

### Understanding the Metrics

#### Sharpe Ratio
- **< 1.0**: Poor risk-adjusted returns
- **1.0 - 2.0**: Good risk-adjusted returns
- **> 2.0**: Excellent risk-adjusted returns

#### Max Drawdown
- Measures largest peak-to-trough decline
- Lower (less negative) is better
- Important for understanding downside risk

#### Calmar Ratio
- Annualized return divided by max drawdown
- Higher is better
- Balances returns with downside risk

### Bull vs Bear Markets

The dashboard automatically identifies bull and bear markets using SPY's 200-day moving average:
- **Bull Market**: SPY trading above 200-day MA
- **Bear Market**: SPY trading below 200-day MA

Use this to understand which strategies excel in different market conditions.

## 🔧 Advanced Features

### Adding New Strategies

1. Create a new strategy file in `strategies/` folder
2. Implement the required `run_backtest()` function:

```python
def run_backtest(start_date, end_date, initial_cash, monthly_investment, verbose=True):
    """
    Run the backtest

    Returns:
        Dictionary with results including:
        - backtest: Backtester instance
        - results: Results dictionary
        - initial_cash, monthly_investment, months_invested
        - total_invested, final_value, net_profit, roi
        - sharpe_ratio, max_drawdown, num_trades
        - trades: List of trades
        - portfolio_history: DataFrame with portfolio values over time
    """
    # Your strategy logic here
    return results_dict
```

3. Add strategy configuration to `strategy_dashboard.py` in `StrategyRegistry.discover_strategies()`:

```python
'your_strategy': {
    'name': 'Your Strategy Name',
    'description': 'Brief description',
    'module': 'your_strategy_file',
    'requires_params': True
}
```

4. Restart the dashboard - it will auto-discover your new strategy!

### Optimization Tips

Based on the dashboard analysis:

1. **High Sharpe, Low Drawdown**: Keep the strategy
2. **Low Sharpe (< 1.0)**: Consider adjusting parameters or risk management
3. **High Max Drawdown (> 40%)**: Add stop-loss rules or position sizing
4. **Low Win Rate (< 40%)**: Review entry/exit signals
5. **Poor Bull/Bear Performance**: Consider regime-specific adaptations

## 📊 Example Comparison: TQQQ Strategies

**TQQQ Buy & Hold vs TQQQ Tactical**

| Metric | Buy & Hold | Tactical | Winner |
|--------|-----------|----------|--------|
| Total Return | 139.47% | 48.62% | Buy & Hold |
| Sharpe Ratio | 2.20 | 2.11 | Buy & Hold |
| Max Drawdown | -38.46% | -28.39% | Tactical |
| # Trades | 31 | 57 | Buy & Hold (simpler) |

**Insight**: In the 2022-2024 bull market, buy & hold significantly outperformed. However, tactical strategy offers better downside protection (lower drawdown) which may be valuable in future bear markets.

## 🛠️ Troubleshooting

### Dashboard won't load
```bash
# Check if streamlit is running
ps aux | grep streamlit

# Restart if needed
pkill -f streamlit
streamlit run strategy_dashboard.py
```

### Data download errors
- Check internet connection
- Yahoo Finance may have rate limits
- Try running backtest individually first

### Strategies not appearing
- Ensure strategy file is in `strategies/` folder
- Check that `run_backtest()` function exists
- Add strategy to registry in `strategy_dashboard.py`

## 📝 Performance Tips

1. **Shorter Date Ranges**: Faster backtests, less data to download
2. **Fewer Strategies**: Run 2-3 strategies at a time for best performance
3. **Cache Results**: Results are stored in session state - no need to re-run
4. **Parallel Processing**: Dashboard runs strategies sequentially (safe for market data)

## 🎨 Customization

### Changing Risk-Free Rate
In `strategy_dashboard.py`, modify `MetricsCalculator.calculate_risk_metrics()`:

```python
risk_free_rate = 0.02  # Change to your preferred rate (default 2%)
```

### Adjusting Market Regime Detection
In `MetricsCalculator.identify_market_regimes()`:

```python
spy_data['MA200'] = spy_data['Close'].rolling(window=200).mean()  # Change period
```

## 📚 Resources

- **Sharpe Ratio**: [Investopedia](https://www.investopedia.com/terms/s/sharperatio.asp)
- **Sortino Ratio**: [Investopedia](https://www.investopedia.com/terms/s/sortinoratio.asp)
- **Maximum Drawdown**: [Investopedia](https://www.investopedia.com/terms/m/maximum-drawdown-mdd.asp)
- **Dollar-Cost Averaging**: [Investopedia](https://www.investopedia.com/terms/d/dollarcostaveraging.asp)

## 🤝 Contributing

To add more features or strategies:

1. Create new strategy files in `strategies/`
2. Register them in the dashboard
3. Test thoroughly with different parameters
4. Document performance characteristics

## ⚠️ Disclaimer

This dashboard is for educational and research purposes only. Past performance does not guarantee future results. Always do your own due diligence before investing real money.

---

**Built with**: Python, Streamlit, Plotly, pandas, yfinance, scipy

**Last Updated**: January 2025
