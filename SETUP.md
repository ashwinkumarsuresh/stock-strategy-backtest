# Setup Guide

## Installation

1. **Clone the repository**
```bash
git clone https://github.com/ashwinkumarsuresh/stock-strategy-backtest.git
cd stock-strategy-backtest
```

2. **Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

## Custom Investment History (Optional)

If you want to backtest with your own investment history:

1. **Copy the example file**
```bash
cp custom_investment_backtest.example.py custom_investment_backtest.py
```

2. **Edit the file and replace the example data with your own investment history**
```python
INVESTMENT_HISTORY = [
    ('2022-11-01', 1000),   # Your first investment
    ('2022-12-01', 500),    # Monthly DCA
    # ... add your transactions
    ('2024-06-15', -1000),  # Withdrawals use negative amounts
]
```

3. **The dashboard will automatically use your custom schedule** when you select strategies

> **Note**: `custom_investment_backtest.py` is gitignored to protect your privacy. Only the example file is tracked in version control.

## Running the Dashboard

```bash
streamlit run strategy_dashboard.py
```

The dashboard will open at http://localhost:8501

## Project Structure

```
.
├── strategy_dashboard.py           # Main Streamlit dashboard
├── custom_investment_backtest.py   # Your personal investment history (not in git)
├── custom_investment_backtest.example.py  # Example template
├── strategies/                     # Strategy implementations
│   ├── simple_backtest.py         # Base backtesting engine
│   ├── tqqq_buy_hold.py           # Buy & Hold strategy
│   ├── tqqq_tactical.py           # Tactical 20/100 MA strategy
│   ├── tqqq_fast_tactical.py      # Fast 10/50 MA strategy
│   ├── tqqq_medium_tactical.py    # Medium 20/50 MA strategy
│   └── tqqq_ultra_fast_tactical.py # Ultra Fast 10/100 MA strategy
└── requirements.txt                # Python dependencies
```

## Features

- **Multiple Strategies**: Compare 5+ TQQQ tactical strategies
- **Custom Investment Schedules**: Test with irregular deposits/withdrawals
- **Comprehensive Metrics**: ROI, Sharpe Ratio, Max Drawdown, XIRR, and more
- **Interactive Charts**: Plotly-powered visualizations
- **Market Regime Analysis**: Bull/Bear market performance
- **Modern UI**: Professional dark-themed dashboard

## Strategies Available

1. **TQQQ Buy & Hold**: Simple buy and hold with monthly DCA
2. **TQQQ Tactical (20/100 MA)**: Switch between TQQQ and SHY based on QQQ moving averages
3. **TQQQ Fast Tactical (10/50 MA)**: Faster signals, lower drawdown
4. **TQQQ Medium Tactical (20/50 MA)**: Balanced approach
5. **TQQQ Ultra Fast Tactical (10/100 MA)**: Responsive short-term with long-term confirmation

## Privacy & Security

This project is designed with privacy in mind:

- Personal investment data is kept in `custom_investment_backtest.py` (gitignored)
- No API keys or credentials required
- All data is processed locally
- Market data fetched from Yahoo Finance (free, no authentication)

## Contributing

Feel free to:
- Add new strategies to the `strategies/` folder
- Improve the dashboard UI
- Add new metrics or visualizations
- Report bugs or suggest features via GitHub Issues

## License

MIT License - feel free to use and modify as needed.
