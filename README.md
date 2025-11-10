# QuantConnect Lite Backtesting Setup

This project is set up for backtesting trading strategies using QuantConnect Lean.

## Project Structure

```
.
├── venv/                 # Virtual environment
├── strategies/           # Your trading strategies
│   └── main.py          # Sample buy-and-hold strategy
├── data/                # Local market data (if any)
├── output/              # Backtest results and logs
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Getting Started

### 1. Activate Virtual Environment

```bash
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows
```

### 2. Running a Backtest

**Option A: Simple Python Backtester (Recommended for Getting Started)**

Run the simple backtesting framework that doesn't require Docker or QuantConnect cloud:

```bash
./venv/bin/python strategies/simple_backtest.py
```

This will:
- Download historical data from Yahoo Finance
- Run a buy-and-hold strategy on SPY (2020-2023)
- Display performance metrics
- Generate a chart (backtest_results.png)

**Option B: QuantConnect LEAN (Requires Docker and Cloud Credentials)**

To run with the official QuantConnect LEAN engine:

```bash
lean backtest "strategies/main.py"
```

Note: This requires Docker installation and QuantConnect API credentials.

### 3. Customize Your Strategy

**For Simple Backtester (simple_backtest.py):**

Edit the `buy_and_hold_strategy` function or create your own:

```python
def my_strategy(backtester, date, prices):
    """Your custom strategy logic"""
    # Example: Buy when price drops below moving average
    if 'SPY' in prices:
        if prices['SPY'] < some_indicator:
            backtester.buy('SPY', shares, prices['SPY'])
```

**For QuantConnect LEAN (main.py):**

Edit [strategies/main.py](strategies/main.py) to implement QuantConnect-style trading logic:

- `Initialize()`: Set up your algorithm parameters, subscriptions, indicators, etc.
- `OnData()`: Handle incoming market data and make trading decisions
- `OnEndOfDay()`: Optional end-of-day processing

## Key QuantConnect Concepts

### Data Subscriptions
```python
self.AddEquity("SPY", Resolution.Daily)  # Add stock data
self.AddForex("EURUSD", Resolution.Hour) # Add forex data
self.AddCrypto("BTCUSD", Resolution.Minute) # Add crypto data
```

### Making Trades
```python
self.SetHoldings("SPY", 0.5)  # Allocate 50% of portfolio to SPY
self.MarketOrder("AAPL", 100)  # Buy 100 shares of AAPL
self.LimitOrder("MSFT", 50, 300)  # Buy 50 shares at $300
```

### Indicators
```python
self.sma = self.SMA("SPY", 20)  # 20-day simple moving average
self.rsi = self.RSI("SPY", 14)  # 14-day RSI
```

## Resources

- [QuantConnect Documentation](https://www.quantconnect.com/docs)
- [Algorithm Examples](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework)
- [Lean CLI Documentation](https://www.quantconnect.com/docs/v2/lean-cli)

## Notes

- The sample strategy is a simple buy-and-hold for demonstration
- Modify backtest dates in `Initialize()` method
- Initial cash is set to $100,000 (configurable)
- Results will be saved in the output directory
