"""
Strategy Comparison Dashboard
Comprehensive financial analysis and comparison tool for trading strategies
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import importlib
import sys
import os
import json
from pathlib import Path
import yfinance as yf
from scipy import stats
from pyxirr import xirr
import hashlib

# Add strategies folder to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'strategies'))

# Page configuration
st.set_page_config(
    page_title="Strategy Performance Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Authentication
def check_password():
    """Returns `True` if the user had the correct password."""

    def password_entered():
        """Checks whether a password entered by the user is correct."""
        username = st.session_state.get("username", "")
        password = st.session_state.get("password", "")

        # Get password hash from environment variable
        # If not set, use default password: stockstrategy2024
        admin_password_hash = os.environ.get(
            "ADMIN_PASSWORD_HASH",
            "d23afce6ebe55120da89ee5e7849be26d05b1e573068ab6499cfe6906a65013d"
        )

        # Hash the entered password for comparison
        password_hash = hashlib.sha256(password.encode()).hexdigest()

        # Check credentials
        if username == "admin" and password_hash == admin_password_hash:
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # Don't store password
            del st.session_state["username"]  # Don't store username
        else:
            st.session_state["password_correct"] = False

    # Return True if password is validated
    if st.session_state.get("password_correct", False):
        return True

    # Show login form
    st.markdown("""
        <style>
        .login-container {
            max-width: 400px;
            margin: 100px auto;
            padding: 40px;
            background: rgba(26, 29, 53, 0.9);
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        }
        .login-header {
            text-align: center;
            color: #4A9EFF;
            font-size: 24px;
            margin-bottom: 30px;
        }
        </style>
        <div class="login-container">
            <div class="login-header">📊 Strategy Dashboard Login</div>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.text_input("Username", key="username", on_change=password_entered)
        st.text_input("Password", type="password", key="password", on_change=password_entered)

        if "password_correct" in st.session_state and not st.session_state["password_correct"]:
            st.error("😕 Username or password incorrect")

    return False

# Check authentication before running the rest of the app
if not check_password():
    st.stop()

# Custom CSS - Modern FinTech Design
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global Styles */
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Main Background - Dark Theme */
    .stApp {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1d35 100%);
    }

    /* Header Styling */
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        padding: 2rem 0 1rem 0;
        letter-spacing: -0.02em;
    }

    /* Strategy Card */
    .strategy-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }

    .strategy-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 48px rgba(102, 126, 234, 0.3);
        border-color: rgba(102, 126, 234, 0.5);
    }

    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        border: 1px solid rgba(102, 126, 234, 0.2);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        transition: all 0.3s ease;
    }

    .metric-card:hover {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
        border-color: rgba(102, 126, 234, 0.4);
        transform: translateY(-2px);
    }

    .metric-card h3 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    .metric-card p {
        margin: 0.5rem 0 0 0;
        color: #a0aec0;
        font-size: 0.875rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Color Indicators */
    .positive {
        color: #10b981;
        font-weight: 600;
    }

    .negative {
        color: #ef4444;
        font-weight: 600;
    }

    .neutral {
        color: #8b9dc3;
        font-weight: 600;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.95) 0%, rgba(30, 41, 59, 0.95) 100%);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }

    [data-testid="stSidebar"] .stMarkdown {
        color: #e2e8f0;
    }

    /* Metric Components */
    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1rem;
        transition: all 0.3s ease;
    }

    [data-testid="stMetric"]:hover {
        background: rgba(255, 255, 255, 0.05);
        border-color: rgba(102, 126, 234, 0.3);
        transform: translateY(-2px);
    }

    [data-testid="stMetricLabel"] {
        color: #a0aec0 !important;
        font-size: 0.875rem !important;
        font-weight: 500 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    [data-testid="stMetricValue"] {
        color: #f8fafc !important;
        font-size: 1.875rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
    }

    [data-testid="stMetricDelta"] {
        font-weight: 600 !important;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 4px;
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background: transparent;
        border-radius: 8px;
        color: #a0aec0;
        font-weight: 500;
        padding: 0 24px;
        transition: all 0.3s ease;
    }

    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(102, 126, 234, 0.1);
        color: #e2e8f0;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        font-weight: 600;
    }

    /* DataFrames */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }

    /* Headers */
    h1, h2, h3 {
        color: #f8fafc !important;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    h1 {
        font-size: 2.5rem;
    }

    h2 {
        font-size: 2rem;
        margin-top: 2rem;
    }

    h3 {
        font-size: 1.5rem;
    }

    /* Text */
    p, span, div {
        color: #e2e8f0;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }

    /* Success/Info/Warning/Error Messages */
    .stSuccess, .stInfo, .stWarning, .stError {
        border-radius: 12px;
        border-left-width: 4px;
    }

    /* Progress Bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }

    /* Selectbox and Input */
    .stSelectbox, .stMultiSelect, .stTextInput, .stNumberInput, .stDateInput {
        border-radius: 8px;
    }

    /* Charts Background */
    .js-plotly-plot {
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.02);
        padding: 1rem;
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }

    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 5px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }

    /* Dividers */
    hr {
        border-color: rgba(255, 255, 255, 0.1);
        margin: 2rem 0;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 8px;
        color: #f8fafc;
        font-weight: 600;
    }

    /* Spinner */
    .stSpinner > div {
        border-top-color: #667eea !important;
    }
</style>
""", unsafe_allow_html=True)


# Dark Theme Template for Plotly Charts
def apply_dark_theme(fig):
    """Apply modern dark theme to Plotly charts"""
    fig.update_layout(
        template='plotly_dark',
        plot_bgcolor='rgba(10, 14, 39, 0.5)',
        paper_bgcolor='rgba(10, 14, 39, 0)',
        font=dict(
            family='Inter, sans-serif',
            size=12,
            color='#e2e8f0'
        ),
        title=dict(
            font=dict(size=18, color='#f8fafc', family='Inter, sans-serif'),
            x=0.5,
            xanchor='center'
        ),
        xaxis=dict(
            gridcolor='rgba(255, 255, 255, 0.1)',
            zerolinecolor='rgba(255, 255, 255, 0.1)',
            color='#a0aec0'
        ),
        yaxis=dict(
            gridcolor='rgba(255, 255, 255, 0.1)',
            zerolinecolor='rgba(255, 255, 255, 0.1)',
            color='#a0aec0'
        ),
        legend=dict(
            bgcolor='rgba(26, 29, 53, 0.8)',
            bordercolor='rgba(102, 126, 234, 0.3)',
            borderwidth=1,
            font=dict(color='#e2e8f0')
        ),
        hovermode='x unified',
        hoverlabel=dict(
            bgcolor='rgba(26, 29, 53, 0.95)',
            font_size=12,
            font_family='Inter, sans-serif',
            bordercolor='rgba(102, 126, 234, 0.5)'
        )
    )
    return fig


# Strategy Registry
class StrategyRegistry:
    """Auto-discover and manage available strategies"""

    def __init__(self, strategies_path='strategies'):
        self.strategies_path = strategies_path
        self.strategies = {}
        self.discover_strategies()

    def discover_strategies(self):
        """Auto-discover all strategy files"""
        strategies_dir = Path(self.strategies_path)

        # Define strategy configurations
        strategy_configs = {
            'tqqq_buy_hold': {
                'name': 'TQQQ Buy & Hold',
                'description': 'Simple buy and hold TQQQ with monthly DCA',
                'module': 'tqqq_buy_hold',
                'requires_params': True
            },
            'tqqq_tactical': {
                'name': 'TQQQ Tactical (100/20 MA)',
                'description': 'Tactical allocation between TQQQ and SHY based on QQQ moving averages',
                'module': 'tqqq_tactical',
                'requires_params': True
            },
            'tqqq_self_signal_fast': {
                'name': 'TQQQ Self-Signal Fast (20/50 MA)',
                'description': 'Uses TQQQ price vs its own MAs - Sell below 50MA, Buy above 20MA',
                'module': 'tqqq_self_signal_fast',
                'requires_params': True
            },
            'tqqq_self_signal_stable': {
                'name': 'TQQQ Self-Signal Stable (20/100 MA)',
                'description': 'Uses TQQQ price vs its own MAs - Sell below 100MA, Buy above 20MA (wider buffer)',
                'module': 'tqqq_self_signal_stable',
                'requires_params': True
            },
            'tqqq_self_signal_20_45': {
                'name': 'TQQQ Self-Signal Custom (20/45 MA)',
                'description': 'Hold TQQQ if ≥45MA OR ≥20MA, Sell to SHY if <20MA (buffer zone strategy)',
                'module': 'tqqq_self_signal_20_45',
                'requires_params': True
            },
            'tqqq_self_signal_20_43': {
                'name': 'TQQQ Self-Signal Custom (20/43 MA)',
                'description': 'Hold TQQQ if ≥43MA OR ≥20MA, Sell to SHY if <20MA (narrow buffer zone)',
                'module': 'tqqq_self_signal_20_43',
                'requires_params': True
            },
            'tqqq_self_signal_14_45': {
                'name': 'TQQQ Self-Signal Custom (14/45 MA)',
                'description': 'Hold TQQQ if ≥45MA OR ≥14MA, Sell to SHY if <14MA (tighter buffer zone)',
                'module': 'tqqq_self_signal_14_45',
                'requires_params': True
            },
            'simple_backtest': {
                'name': 'SPY Buy & Hold',
                'description': 'Simple SPY buy and hold strategy',
                'module': 'simple_backtest',
                'requires_params': False
            }
        }

        # Load strategies
        for key, config in strategy_configs.items():
            module_path = strategies_dir / f"{config['module']}.py"
            if module_path.exists():
                self.strategies[key] = config

    def get_available_strategies(self):
        """Get list of available strategy names"""
        return {k: v['name'] for k, v in self.strategies.items()}

    def get_strategy_info(self, strategy_key):
        """Get detailed info about a strategy"""
        return self.strategies.get(strategy_key)


# Financial Metrics Calculator
class MetricsCalculator:
    """Calculate comprehensive financial metrics"""

    @staticmethod
    def calculate_returns(portfolio_values, total_invested):
        """Calculate various return metrics"""
        final_value = portfolio_values.iloc[-1]
        initial_value = total_invested

        # Total return
        total_return = ((final_value - initial_value) / initial_value) * 100

        # Annualized return
        days = len(portfolio_values)
        years = days / 252  # Trading days
        annualized_return = (((final_value / initial_value) ** (1 / years)) - 1) * 100 if years > 0 else 0

        # Monthly returns
        monthly_returns = portfolio_values.resample('ME').last().pct_change().dropna()

        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'monthly_returns': monthly_returns
        }

    @staticmethod
    def calculate_risk_metrics(portfolio_values, returns):
        """Calculate risk-adjusted metrics"""
        daily_returns = portfolio_values.pct_change().dropna()

        # Volatility (annualized)
        volatility = daily_returns.std() * np.sqrt(252) * 100

        # Sharpe Ratio (assuming 2% risk-free rate)
        risk_free_rate = 0.02
        excess_returns = daily_returns - (risk_free_rate / 252)
        sharpe_ratio = np.sqrt(252) * excess_returns.mean() / daily_returns.std() if daily_returns.std() != 0 else 0

        # Sortino Ratio (downside deviation)
        downside_returns = daily_returns[daily_returns < 0]
        downside_std = downside_returns.std() * np.sqrt(252)
        sortino_ratio = (returns['annualized_return'] / 100 - risk_free_rate) / downside_std if downside_std != 0 else 0

        # Maximum Drawdown
        rolling_max = portfolio_values.expanding().max()
        drawdown = (portfolio_values - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100

        # Calmar Ratio
        calmar_ratio = (returns['annualized_return'] / abs(max_drawdown)) if max_drawdown != 0 else 0

        # Value at Risk (95%)
        var_95 = np.percentile(daily_returns, 5) * 100

        return {
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'max_drawdown': max_drawdown,
            'calmar_ratio': calmar_ratio,
            'var_95': var_95,
            'daily_returns': daily_returns
        }

    @staticmethod
    def calculate_xirr(backtest_result):
        """Calculate XIRR (Internal Rate of Return) from backtest results"""
        try:
            cash_flows = []

            # Get the backtester object
            bt = backtest_result.get('backtest')
            if not bt:
                return None

            # Add initial investment as negative cash flow
            if hasattr(bt, 'initial_cash') or hasattr(bt, 'initial_cash_only'):
                initial = bt.initial_cash_only if hasattr(bt, 'initial_cash_only') else bt.initial_cash
                if hasattr(bt, 'dates') and len(bt.dates) > 0:
                    cash_flows.append((bt.dates[0], -initial))

            # Add monthly investments as negative cash flows
            if hasattr(bt, 'monthly_investment') and bt.monthly_investment > 0:
                if hasattr(bt, 'months_invested') and bt.months_invested > 0:
                    # Approximate monthly investment dates
                    for i in range(bt.months_invested):
                        if i < len(bt.dates):
                            # Find dates where investments likely occurred
                            # We'll use a simple approach: spread them across the period
                            idx = min(int(i * len(bt.dates) / bt.months_invested), len(bt.dates) - 1)
                            cash_flows.append((bt.dates[idx], -bt.monthly_investment))

            # Add final portfolio value as positive cash flow
            final_value = backtest_result.get('final_value', 0)
            if hasattr(bt, 'dates') and len(bt.dates) > 0:
                cash_flows.append((bt.dates[-1], final_value))

            # Calculate XIRR
            if len(cash_flows) >= 2:
                result = xirr(cash_flows)
                return result * 100 if result else None
            return None

        except Exception as e:
            return None

    @staticmethod
    def calculate_trade_statistics(trades):
        """Calculate trade performance metrics"""
        if not trades:
            return {}

        buy_trades = [t for t in trades if t['action'] == 'BUY']
        sell_trades = [t for t in trades if t['action'] == 'SELL']

        # Calculate profits for matched buy-sell pairs
        profits = []
        if len(sell_trades) > 0:
            for i, sell in enumerate(sell_trades):
                if i < len(buy_trades):
                    buy = buy_trades[i]
                    profit = (sell['price'] - buy['price']) * min(sell['shares'], buy['shares'])
                    profits.append(profit)

        winning_trades = [p for p in profits if p > 0]
        losing_trades = [p for p in profits if p < 0]

        return {
            'total_trades': len(trades),
            'buy_trades': len(buy_trades),
            'sell_trades': len(sell_trades),
            'win_rate': (len(winning_trades) / len(profits) * 100) if profits else 0,
            'avg_win': np.mean(winning_trades) if winning_trades else 0,
            'avg_loss': np.mean(losing_trades) if losing_trades else 0,
            'profit_factor': (sum(winning_trades) / abs(sum(losing_trades))) if losing_trades and sum(losing_trades) != 0 else float('inf')
        }

    @staticmethod
    def identify_market_regimes(benchmark_symbol='SPY', start_date=None, end_date=None):
        """Identify bull and bear market periods"""
        spy_data = yf.download(benchmark_symbol, start=start_date, end=end_date, progress=False)

        if spy_data.empty:
            return []

        # Handle multi-index columns from yfinance
        if isinstance(spy_data.columns, pd.MultiIndex):
            spy_data.columns = spy_data.columns.get_level_values(0)

        # Flatten the dataframe if needed - ensure we have a Series
        if isinstance(spy_data['Close'], pd.DataFrame):
            close_prices = spy_data['Close'].iloc[:, 0]  # Get first column if DataFrame
        else:
            close_prices = spy_data['Close']

        # Calculate 200-day moving average
        ma200 = close_prices.rolling(window=200).mean()

        # Identify regime changes - create comparison mask
        is_bull = close_prices > ma200

        # Create regime series
        regime = pd.Series('Bear', index=close_prices.index)
        regime[is_bull] = 'Bull'

        spy_data['Regime'] = regime
        spy_data['Regime_Change'] = spy_data['Regime'] != spy_data['Regime'].shift(1)

        # Extract regime periods
        regimes = []
        current_regime = None
        start = None

        for date, row in spy_data.iterrows():
            if pd.notna(row['Regime']):
                if row['Regime_Change'] or current_regime is None:
                    if current_regime is not None:
                        regimes.append({
                            'start': start,
                            'end': date,
                            'regime': current_regime
                        })
                    current_regime = row['Regime']
                    start = date

        # Add final regime
        if current_regime is not None:
            regimes.append({
                'start': start,
                'end': spy_data.index[-1],
                'regime': current_regime
            })

        return regimes


# Strategy Runner
def run_strategy(strategy_key, start_date, end_date, initial_cash, monthly_investment):
    """Run a strategy with given parameters"""

    # Import the strategy module
    if strategy_key == 'tqqq_buy_hold':
        from tqqq_buy_hold import run_backtest
        return run_backtest(start_date, end_date, initial_cash, monthly_investment, verbose=False)

    elif strategy_key == 'tqqq_tactical':
        # Need to create a modified version of tqqq_tactical that returns results
        from tqqq_tactical import TacticalBacktester, tqqq_tactical_strategy
        import yfinance as yf

        bt = TacticalBacktester(start_date, end_date, initial_cash, monthly_investment)

        # Download data
        qqq_data = bt.get_data('QQQ')
        tqqq_data = bt.get_data('TQQQ')
        shy_data = bt.get_data('SHY')

        if all([qqq_data is not None, tqqq_data is not None, shy_data is not None]):
            data_dict = {'QQQ': qqq_data, 'TQQQ': tqqq_data, 'SHY': shy_data}

            def strategy_wrapper(backtester, date, prices):
                tqqq_tactical_strategy(backtester, date, prices, data_dict, 20, 100)

            bt.run_strategy(strategy_wrapper, data_dict)
            results = bt.get_results()

            net_profit = results['Final Portfolio Value'] - bt.total_invested
            roi = (net_profit / bt.total_invested) * 100

            return {
                'backtest': bt,
                'results': results,
                'initial_cash': bt.initial_cash_only,
                'monthly_investment': bt.monthly_investment,
                'months_invested': bt.months_invested,
                'total_invested': bt.total_invested,
                'final_value': results['Final Portfolio Value'],
                'net_profit': net_profit,
                'roi': roi,
                'sharpe_ratio': results['Sharpe Ratio'],
                'max_drawdown': results['Max Drawdown (%)'],
                'num_trades': results['Number of Trades'],
                'trades': bt.trades,
                'portfolio_history': results['Portfolio History']
            }

    elif strategy_key == 'simple_backtest':
        # SPY Buy & Hold strategy with monthly DCA
        from simple_backtest import SimpleBacktester, buy_and_hold_with_dca_strategy

        bt = SimpleBacktester(start_date, end_date, initial_cash, monthly_investment)
        spy_data = bt.get_data('SPY')

        if spy_data is not None:
            bt.run_strategy(buy_and_hold_with_dca_strategy, {'SPY': spy_data})
            results = bt.get_results()

            net_profit = results['Final Portfolio Value'] - bt.total_invested
            roi = (net_profit / bt.total_invested) * 100

            return {
                'backtest': bt,
                'results': results,
                'initial_cash': initial_cash,
                'monthly_investment': monthly_investment,
                'months_invested': bt.months_invested,
                'total_invested': bt.total_invested,
                'final_value': results['Final Portfolio Value'],
                'net_profit': net_profit,
                'roi': roi,
                'sharpe_ratio': results['Sharpe Ratio'],
                'max_drawdown': results['Max Drawdown (%)'],
                'num_trades': results['Number of Trades'],
                'trades': bt.trades,
                'portfolio_history': results['Portfolio History']
            }

    elif strategy_key == 'sma_crossover':
        # SPY SMA Crossover strategy with monthly DCA
        from sma_crossover import sma_crossover_strategy
        from simple_backtest import SimpleBacktester

        bt = SimpleBacktester(start_date, end_date, initial_cash, monthly_investment)
        spy_data = bt.get_data('SPY')

        if spy_data is not None:
            def strategy_wrapper(backtester, date, prices):
                sma_crossover_strategy(backtester, date, prices, 50, 200, {'SPY': spy_data})

            bt.run_strategy(strategy_wrapper, {'SPY': spy_data})
            results = bt.get_results()

            net_profit = results['Final Portfolio Value'] - bt.total_invested
            roi = (net_profit / bt.total_invested) * 100

            return {
                'backtest': bt,
                'results': results,
                'initial_cash': initial_cash,
                'monthly_investment': monthly_investment,
                'months_invested': bt.months_invested,
                'total_invested': bt.total_invested,
                'final_value': results['Final Portfolio Value'],
                'net_profit': net_profit,
                'roi': roi,
                'sharpe_ratio': results['Sharpe Ratio'],
                'max_drawdown': results['Max Drawdown (%)'],
                'num_trades': results['Number of Trades'],
                'trades': bt.trades,
                'portfolio_history': results['Portfolio History']
            }

    elif strategy_key == 'tqqq_self_signal_fast':
        # TQQQ Self-Signal Fast (20/50 MA) strategy
        from tqqq_self_signal_fast import run_backtest
        results = run_backtest(start_date, end_date, initial_cash, monthly_investment, verbose=False)

        if results and 'backtest' in results:
            bt = results['backtest']
            # Calculate correct ROI using total_invested (not just initial_cash)
            correct_roi = ((results['Final Portfolio Value'] - bt.total_invested) / bt.total_invested) * 100

            # Normalize result keys to match dashboard expectations
            normalized = {
                'backtest': bt,
                'total_invested': bt.total_invested,
                'final_value': results['Final Portfolio Value'],
                'net_profit': results['Final Portfolio Value'] - bt.total_invested,
                'roi': correct_roi,
                'sharpe_ratio': results['Sharpe Ratio'],
                'max_drawdown': results['Max Drawdown (%)'],
                'num_trades': results['Number of Trades'],
                'trades': bt.trades,
                'portfolio_history': results['Portfolio History']
            }
            return normalized
        return None

    elif strategy_key == 'tqqq_self_signal_stable':
        # TQQQ Self-Signal Stable (20/100 MA) strategy
        from tqqq_self_signal_stable import run_backtest
        results = run_backtest(start_date, end_date, initial_cash, monthly_investment, verbose=False)

        if results and 'backtest' in results:
            bt = results['backtest']
            # Calculate correct ROI using total_invested (not just initial_cash)
            correct_roi = ((results['Final Portfolio Value'] - bt.total_invested) / bt.total_invested) * 100

            # Normalize result keys to match dashboard expectations
            normalized = {
                'backtest': bt,
                'total_invested': bt.total_invested,
                'final_value': results['Final Portfolio Value'],
                'net_profit': results['Final Portfolio Value'] - bt.total_invested,
                'roi': correct_roi,
                'sharpe_ratio': results['Sharpe Ratio'],
                'max_drawdown': results['Max Drawdown (%)'],
                'num_trades': results['Number of Trades'],
                'trades': bt.trades,
                'portfolio_history': results['Portfolio History']
            }
            return normalized
        return None

    return None


def run_strategy_with_custom_schedule(strategy_key, start_date, end_date):
    """Run a strategy with the user's actual investment history"""
    from custom_investment_backtest import CustomInvestmentBacktester, INVESTMENT_HISTORY

    # Filter investment history to match date range
    filtered_history = [
        (date, amount) for date, amount in INVESTMENT_HISTORY
        if start_date <= date <= end_date
    ]

    if not filtered_history:
        return None

    # Get the earliest date from history or start_date
    history_start = min(filtered_history[0][0], start_date)

    bt = CustomInvestmentBacktester(history_start, end_date)
    bt.verbose = False  # Disable verbose output for dashboard
    bt.set_investment_schedule(filtered_history)

    # Download market data
    qqq_data = bt.get_data('QQQ')
    tqqq_data = bt.get_data('TQQQ')
    shy_data = bt.get_data('SHY')

    if not all([qqq_data is not None, tqqq_data is not None, shy_data is not None]):
        return None

    data_dict = {'QQQ': qqq_data, 'TQQQ': tqqq_data, 'SHY': shy_data}

    # Run strategy based on type
    if strategy_key == 'tqqq_tactical':
        from tqqq_tactical import tqqq_tactical_strategy

        def strategy_wrapper(backtester, date, prices):
            backtester.add_scheduled_investment(date)
            tqqq_tactical_strategy(backtester, date, prices, data_dict, 20, 100)

        bt.run_strategy(strategy_wrapper, data_dict)

    elif strategy_key == 'tqqq_self_signal_fast':
        from tqqq_self_signal_fast import tqqq_self_signal_fast_strategy

        def strategy_wrapper(backtester, date, prices):
            backtester.add_scheduled_investment(date)
            tqqq_self_signal_fast_strategy(backtester, date, prices, data_dict, 20, 50)

        bt.run_strategy(strategy_wrapper, data_dict)

    elif strategy_key == 'tqqq_self_signal_stable':
        from tqqq_self_signal_stable import tqqq_self_signal_stable_strategy

        def strategy_wrapper(backtester, date, prices):
            backtester.add_scheduled_investment(date)
            tqqq_self_signal_stable_strategy(backtester, date, prices, data_dict, 20, 100)

        bt.run_strategy(strategy_wrapper, data_dict)

    elif strategy_key == 'tqqq_buy_hold':
        # Buy and hold TQQQ with scheduled investments
        def buy_hold_with_schedule(backtester, date, prices):
            backtester.add_scheduled_investment(date)

            tqqq_symbol = 'TQQQ'
            tqqq_price = float(prices[tqqq_symbol])

            # Invest all available cash
            if backtester.cash > tqqq_price * 2:
                shares_to_buy = int((backtester.cash * 0.99) / tqqq_price)
                if shares_to_buy > 0:
                    backtester.buy(tqqq_symbol, shares_to_buy, tqqq_price)

        bt.run_strategy(buy_hold_with_schedule, data_dict)
    else:
        # Strategy not supported with custom schedule
        return None

    # Calculate results
    portfolio_values = pd.Series(bt.portfolio_value, index=bt.dates)
    final_value = portfolio_values.iloc[-1] if len(portfolio_values) > 0 else 0
    net_profit = final_value - bt.net_invested
    roi = (net_profit / bt.net_invested * 100) if bt.net_invested > 0 else 0

    daily_returns = portfolio_values.pct_change().dropna()
    sharpe_ratio = (np.sqrt(252) * daily_returns.mean() / daily_returns.std()) \
                   if len(daily_returns) > 0 and daily_returns.std() != 0 else 0

    rolling_max = portfolio_values.expanding().max()
    drawdown = (portfolio_values - rolling_max) / rolling_max
    max_drawdown = drawdown.min() * 100

    # Create portfolio history DataFrame to match standard format
    portfolio_history = pd.DataFrame({
        'Portfolio Value': portfolio_values
    })

    return {
        'backtest': bt,
        'total_invested': bt.total_invested,
        'total_withdrawn': bt.total_withdrawn,
        'net_invested': bt.net_invested,
        'final_value': final_value,
        'net_profit': net_profit,
        'roi': roi,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown,
        'num_trades': len(bt.trades),
        'trades': bt.trades,
        'portfolio_history': portfolio_history
    }


# ==================== TAX CALCULATION FUNCTIONS ====================

def calculate_taxes_on_trades(trades, short_term_rate=0.32, long_term_rate=0.15, state_rate=0.093):
    """
    Calculate taxes on realized gains from trades

    Args:
        trades: List of trade dictionaries
        short_term_rate: Federal short-term capital gains rate (default 32%)
        long_term_rate: Federal long-term capital gains rate (default 15%)
        state_rate: State tax rate - California (default 9.3%)

    Returns:
        Dictionary with tax analysis
    """
    # Track cost basis using FIFO
    inventory = {}  # {symbol: [(shares, price, date), ...]}
    annual_taxes = {}  # {year: {short_term_gains, long_term_gains, taxes}}
    total_short_term_gains = 0
    total_long_term_gains = 0
    total_taxes_paid = 0

    for trade in trades:
        if trade['action'] == 'DEPOSIT':
            continue

        symbol = trade['symbol']
        shares = trade['shares']
        price = trade['price']
        date = trade.get('date')

        if not date:
            continue

        # Convert to datetime if needed
        if isinstance(date, pd.Timestamp):
            trade_date = date
        else:
            trade_date = pd.to_datetime(date)

        year = trade_date.year

        if year not in annual_taxes:
            annual_taxes[year] = {
                'short_term_gains': 0,
                'long_term_gains': 0,
                'short_term_losses': 0,
                'long_term_losses': 0,
                'taxes': 0,
                'trades': 0
            }

        if trade['action'] == 'BUY':
            # Add to inventory
            if symbol not in inventory:
                inventory[symbol] = []
            inventory[symbol].append({
                'shares': shares,
                'price': price,
                'date': trade_date
            })
            annual_taxes[year]['trades'] += 1

        elif trade['action'] == 'SELL':
            if symbol not in inventory or not inventory[symbol]:
                continue

            shares_to_sell = shares
            realized_gain = 0
            short_term_gain = 0
            long_term_gain = 0

            # FIFO: sell oldest shares first
            while shares_to_sell > 0 and inventory[symbol]:
                lot = inventory[symbol][0]
                lot_shares = min(lot['shares'], shares_to_sell)

                # Calculate gain
                gain = lot_shares * (price - lot['price'])

                # Determine holding period
                holding_days = (trade_date - lot['date']).days

                if holding_days >= 365:
                    # Long-term
                    long_term_gain += gain
                else:
                    # Short-term
                    short_term_gain += gain

                # Update inventory
                lot['shares'] -= lot_shares
                shares_to_sell -= lot_shares

                if lot['shares'] <= 0:
                    inventory[symbol].pop(0)

            # Record gains/losses
            if short_term_gain >= 0:
                annual_taxes[year]['short_term_gains'] += short_term_gain
            else:
                annual_taxes[year]['short_term_losses'] += abs(short_term_gain)

            if long_term_gain >= 0:
                annual_taxes[year]['long_term_gains'] += long_term_gain
            else:
                annual_taxes[year]['long_term_losses'] += abs(long_term_gain)

            annual_taxes[year]['trades'] += 1

    # Calculate taxes for each year with harvest strategy
    for year in sorted(annual_taxes.keys()):
        year_data = annual_taxes[year]

        # Net short-term and long-term separately
        net_short_term = year_data['short_term_gains'] - year_data['short_term_losses']
        net_long_term = year_data['long_term_gains'] - year_data['long_term_losses']

        # Offset losses against gains (harvest strategy)
        if net_short_term < 0 and net_long_term > 0:
            # Use short-term losses to offset long-term gains
            offset = min(abs(net_short_term), net_long_term)
            net_long_term -= offset
            net_short_term += offset
        elif net_long_term < 0 and net_short_term > 0:
            # Use long-term losses to offset short-term gains
            offset = min(abs(net_long_term), net_short_term)
            net_short_term -= offset
            net_long_term += offset

        # Calculate taxes on net gains only
        short_term_tax = max(0, net_short_term) * (short_term_rate + state_rate)
        long_term_tax = max(0, net_long_term) * (long_term_rate + state_rate)

        year_data['net_short_term'] = net_short_term
        year_data['net_long_term'] = net_long_term
        year_data['taxes'] = short_term_tax + long_term_tax

        total_short_term_gains += max(0, net_short_term)
        total_long_term_gains += max(0, net_long_term)
        total_taxes_paid += year_data['taxes']

    return {
        'annual_taxes': annual_taxes,
        'total_short_term_gains': total_short_term_gains,
        'total_long_term_gains': total_long_term_gains,
        'total_gains': total_short_term_gains + total_long_term_gains,
        'total_taxes': total_taxes_paid,
        'total_taxes_paid': total_taxes_paid,
        'effective_tax_rate': (total_taxes_paid / (total_short_term_gains + total_long_term_gains) * 100)
                              if (total_short_term_gains + total_long_term_gains) > 0 else 0
    }


def calculate_xirr(cash_flows, dates, guess=0.1):
    """
    Calculate XIRR (Extended Internal Rate of Return) using Newton-Raphson method

    Args:
        cash_flows: List of cash flows (negative for outflows, positive for inflows)
        dates: List of dates corresponding to cash flows
        guess: Initial guess for the rate (default 0.1 = 10%)

    Returns:
        XIRR as a percentage
    """
    if len(cash_flows) != len(dates):
        return 0

    if len(cash_flows) < 2:
        return 0

    # Convert dates to days from first date
    first_date = dates[0]
    days = [(d - first_date).days for d in dates]

    # Newton-Raphson method
    rate = guess
    max_iterations = 100
    tolerance = 1e-6

    for i in range(max_iterations):
        # Calculate NPV and derivative
        npv = 0
        dnpv = 0

        for j, (cf, day) in enumerate(zip(cash_flows, days)):
            year_frac = day / 365.25
            npv += cf / ((1 + rate) ** year_frac)
            dnpv -= cf * year_frac / ((1 + rate) ** (year_frac + 1))

        # Check convergence
        if abs(npv) < tolerance:
            return rate * 100  # Convert to percentage

        # Newton-Raphson update
        if dnpv == 0:
            return 0

        rate = rate - npv / dnpv

        # Keep rate within reasonable bounds
        if rate < -0.99:
            rate = -0.99
        elif rate > 10:
            rate = 10

    # If we didn't converge, return 0
    return 0


def calculate_after_tax_portfolio(portfolio_df, tax_analysis, initial_cash, total_invested, backtest=None, strategy_name=""):
    """
    Calculate after-tax portfolio value by deducting annual tax payments

    Args:
        portfolio_df: DataFrame with portfolio values
        tax_analysis: Output from calculate_taxes_on_trades
        initial_cash: Initial investment
        total_invested: Total amount invested
        backtest: Backtester object with trades (for XIRR calculation)
        strategy_name: Name of strategy for debug output

    Returns:
        DataFrame with after-tax portfolio values
    """
    if portfolio_df.empty:
        return portfolio_df

    after_tax_df = portfolio_df.copy()
    after_tax_df['After-Tax Portfolio'] = after_tax_df['Portfolio Value'].copy()
    cumulative_taxes = 0

    annual_taxes = tax_analysis.get('annual_taxes', {})

    # Apply annual tax payments on March 15 each year
    for year in sorted(annual_taxes.keys()):
        tax_amount = annual_taxes[year]['taxes']
        if tax_amount > 0:
            # Find March 15 of the NEXT year (taxes for 2023 are paid in March 2024)
            tax_payment_year = year + 1
            tax_date = pd.Timestamp(f'{tax_payment_year}-03-15')

            # Find closest date in portfolio on or after March 15
            future_dates = after_tax_df.index[after_tax_df.index >= tax_date]
            if len(future_dates) > 0:
                payment_date = future_dates[0]
                cumulative_taxes += tax_amount

                # Reduce portfolio by THIS YEAR'S tax amount only (not cumulative)
                after_tax_df.loc[payment_date:, 'After-Tax Portfolio'] -= tax_amount

    # Calculate after-tax metrics
    after_tax_final = after_tax_df['After-Tax Portfolio'].iloc[-1]
    after_tax_roi = ((after_tax_final - total_invested) / total_invested * 100) if total_invested > 0 else 0

    # Calculate after-tax XIRR
    after_tax_xirr = 0
    if backtest is not None and hasattr(backtest, 'trades'):
        # Build cash flow list from trades and tax payments
        cash_flows = []
        dates = []

        # Initial investment (negative outflow)
        cash_flows.append(-initial_cash)
        dates.append(after_tax_df.index[0])

        # Monthly contributions (negative outflows)
        # Check for DEPOSIT trades (SimpleBacktester) OR monthly_contributions (TacticalBacktester)
        # Only use one source to avoid duplicates
        if hasattr(backtest, 'monthly_contributions') and len(backtest.monthly_contributions) > 0:
            # Use monthly_contributions from TacticalBacktester
            for contribution in backtest.monthly_contributions:
                if 'date' in contribution and 'amount' in contribution:
                    cash_flows.append(-contribution['amount'])
                    dates.append(pd.Timestamp(contribution['date']))
        else:
            # Use DEPOSIT trades from SimpleBacktester
            for trade in backtest.trades:
                if trade.get('action') == 'DEPOSIT' and 'date' in trade:
                    cash_flows.append(-trade['cost'])
                    dates.append(pd.Timestamp(trade['date']))

        # Tax payments (negative outflows)
        for year in sorted(annual_taxes.keys()):
            tax_amount = annual_taxes[year]['taxes']
            if tax_amount > 0:
                tax_payment_year = year + 1
                tax_date = pd.Timestamp(f'{tax_payment_year}-03-15')

                # Find closest date in portfolio on or after March 15
                future_dates = after_tax_df.index[after_tax_df.index >= tax_date]
                if len(future_dates) > 0:
                    cash_flows.append(-tax_amount)
                    dates.append(future_dates[0])

        # Final value (positive inflow)
        cash_flows.append(after_tax_final)
        dates.append(after_tax_df.index[-1])

        # Calculate XIRR
        after_tax_xirr = calculate_xirr(cash_flows, dates)

        # Comprehensive debug output for XIRR calculation
        print(f"\n{'='*80}")
        print(f"XIRR Calculation Debug - {strategy_name}")
        print(f"{'='*80}")
        print(f"Total cash flows: {len(cash_flows)}")
        print(f"\nInitial investment:")
        print(f"  ${-cash_flows[0]:,.2f} on {dates[0].date()}")

        # Count monthly contributions
        monthly_count = 0
        monthly_total = 0
        for i in range(1, len(cash_flows) - 1):
            if cash_flows[i] < 0:
                # Check if this is before tax payments start
                if i < len(cash_flows) - 20:  # Rough heuristic
                    monthly_count += 1
                    monthly_total += -cash_flows[i]

        print(f"\nMonthly contributions:")
        print(f"  Count: {monthly_count}")
        print(f"  Total: ${monthly_total:,.2f}")
        if monthly_count > 0:
            print(f"  Average: ${monthly_total / monthly_count:,.2f}")

        # Tax payments
        tax_flows = []
        for i in range(1, len(cash_flows) - 1):
            if cash_flows[i] < 0 and i >= monthly_count + 1:
                tax_flows.append((dates[i], -cash_flows[i]))

        print(f"\nTax payments:")
        print(f"  Count: {len(tax_flows)}")
        if tax_flows:
            print(f"  Total: ${sum(t[1] for t in tax_flows):,.2f}")
            print(f"  First tax: ${tax_flows[0][1]:,.2f} on {tax_flows[0][0].date()}")
            print(f"  Last tax: ${tax_flows[-1][1]:,.2f} on {tax_flows[-1][0].date()}")

        print(f"\nFinal value:")
        print(f"  ${cash_flows[-1]:,.2f} on {dates[-1].date()}")

        print(f"\nCash flow summary:")
        total_outflows = sum(cf for cf in cash_flows if cf < 0)
        total_inflows = sum(cf for cf in cash_flows if cf > 0)
        print(f"  Total outflows: ${-total_outflows:,.2f}")
        print(f"  Total inflows: ${total_inflows:,.2f}")
        print(f"  Net: ${total_inflows + total_outflows:,.2f}")

        print(f"\nXIRR Result: {after_tax_xirr:.2f}%")
        print(f"{'='*80}\n")

    return {
        'portfolio_df': after_tax_df,
        'after_tax_final_value': after_tax_final,
        'after_tax_roi': after_tax_roi,
        'after_tax_xirr': after_tax_xirr,
        'cumulative_taxes': cumulative_taxes
    }


# Main Dashboard
def main():
    st.markdown('<h1 class="main-header">📊 Strategy Performance Dashboard</h1>', unsafe_allow_html=True)

    # Initialize session state
    if 'results' not in st.session_state:
        st.session_state.results = {}

    # Sidebar - Parameters
    st.sidebar.header("⚙️ Configuration")

    # Strategy Registry
    registry = StrategyRegistry()
    available_strategies = registry.get_available_strategies()

    # Strategy Selection
    st.sidebar.subheader("Select Strategies")
    selected_strategies = st.sidebar.multiselect(
        "Choose strategies to compare:",
        options=list(available_strategies.keys()),
        format_func=lambda x: available_strategies[x],
        default=list(available_strategies.keys())[:2] if len(available_strategies) >= 2 else list(available_strategies.keys())
    )

    # Common Parameters
    st.sidebar.subheader("Investment Parameters")

    col1, col2 = st.sidebar.columns(2)
    with col1:
        initial_cash = st.number_input(
            "Initial Investment ($)",
            min_value=100,
            max_value=1000000,
            value=1000,
            step=100
        )

    with col2:
        monthly_investment = st.number_input(
            "Monthly DCA ($)",
            min_value=0,
            max_value=100000,
            value=500,
            step=50
        )

    # Date Range
    st.sidebar.subheader("Backtest Period")

    # Default to last 3 years
    default_start = datetime.now() - timedelta(days=3*365)
    default_end = datetime.now()

    start_date = st.sidebar.date_input(
        "Start Date",
        value=default_start,
        min_value=datetime(2010, 1, 1),
        max_value=datetime.now()
    )

    end_date = st.sidebar.date_input(
        "End Date",
        value=default_end,
        min_value=start_date,
        max_value=datetime.now()
    )

    # Run Button
    run_button = st.sidebar.button("🚀 Run Backtest", type="primary", width='stretch')

    # Advanced Options
    with st.sidebar.expander("🔧 Advanced Options"):
        show_trades = st.checkbox("Show Trade Details", value=False)
        show_monthly = st.checkbox("Show Monthly Breakdown", value=True)
        show_optimization = st.checkbox("Show Optimization Suggestions", value=False)

    # Tax Options
    with st.sidebar.expander("💰 Tax Analysis (CA)"):
        calculate_taxes = st.checkbox("Enable Tax Calculations", value=False,
                                       help="Calculate after-tax returns with annual tax payments on March 15")
        st.caption("📍 Location: California (9.3% state tax)")
        st.caption("📊 Federal Rates:")
        st.caption("• Short-term (<1yr): 32%")
        st.caption("• Long-term (≥1yr): 15%")
        st.caption("💡 Uses tax-loss harvesting strategy")

    # Export Options
    with st.sidebar.expander("💾 Export Options"):
        export_format = st.selectbox("Format", ["JSON", "CSV", "Excel"])
        export_button = st.button("Export Results", width='stretch')

    # Main Content
    if not selected_strategies:
        st.info("👈 Please select at least one strategy from the sidebar to begin.")
        return

    # Run backtests
    if run_button:
        with st.spinner("Running backtests... This may take a minute."):
            st.session_state.results = {}

            progress_bar = st.progress(0)
            for idx, strategy_key in enumerate(selected_strategies):
                result = run_strategy(
                    strategy_key,
                    start_date.strftime("%Y-%m-%d"),
                    end_date.strftime("%Y-%m-%d"),
                    initial_cash,
                    monthly_investment
                )

                # Calculate taxes if enabled
                if calculate_taxes and result and result.get('backtest'):
                    bt = result['backtest']
                    trades = bt.trades if hasattr(bt, 'trades') else []
                    portfolio_df = result.get('portfolio_history', pd.DataFrame())

                    if trades and not portfolio_df.empty:
                        # Calculate taxes
                        tax_analysis = calculate_taxes_on_trades(trades)

                        # Debug: Check if taxes were calculated
                        total_taxes = tax_analysis.get('total_taxes_paid', 0)
                        if total_taxes == 0:
                            # Count sell trades
                            sell_trades = [t for t in trades if t.get('action') == 'SELL']
                            print(f"DEBUG: Total trades: {len(trades)}, SELL trades: {len(sell_trades)}, Taxes: ${total_taxes}")
                            if sell_trades and len(sell_trades) > 0:
                                print(f"DEBUG: First SELL trade: {sell_trades[0]}")

                        after_tax_results = calculate_after_tax_portfolio(
                            portfolio_df,
                            tax_analysis,
                            bt.initial_cash,
                            bt.total_invested,
                            bt,  # Pass backtest object for XIRR calculation
                            strategy_key  # Pass strategy name for debug output
                        )

                        # Add tax results to strategy result
                        result['tax_analysis'] = tax_analysis
                        result['after_tax_portfolio'] = after_tax_results['portfolio_df']
                        result['after_tax_final_value'] = after_tax_results['after_tax_final_value']
                        result['after_tax_roi'] = after_tax_results['after_tax_roi']
                        result['after_tax_xirr'] = after_tax_results['after_tax_xirr']
                        result['cumulative_taxes'] = after_tax_results['cumulative_taxes']
                        result['tax_drag'] = result['roi'] - result['after_tax_roi']

                st.session_state.results[strategy_key] = result
                progress_bar.progress((idx + 1) / len(selected_strategies))

            progress_bar.empty()
            if calculate_taxes:
                st.success("✅ Backtests completed with tax analysis!")
            else:
                st.success("✅ Backtests completed!")

    # Display Results
    if st.session_state.results:
        # Tabs for different views
        tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
            "📈 Overview",
            "💰 Performance Metrics",
            "📊 Comparative Analysis",
            "📋 Trades",
            "🔬 Strategy Deep Dive",
            "💼 Your Investment History",
            "⚡ Optimization"
        ])

        with tab1:
            display_overview(st.session_state.results, available_strategies)

        with tab2:
            display_performance_metrics(st.session_state.results, available_strategies)

        with tab3:
            display_comparative_analysis(st.session_state.results, available_strategies)

        with tab4:
            display_trades(st.session_state.results, available_strategies)

        with tab5:
            display_strategy_deep_dive(st.session_state.results, available_strategies)

        with tab6:
            display_custom_investment_comparison(selected_strategies, available_strategies, start_date, end_date)

        with tab7:
            if show_optimization:
                display_optimization(st.session_state.results, available_strategies)
            else:
                st.info("Enable 'Show Optimization Suggestions' in Advanced Options to see optimization insights.")


def display_overview(results, strategy_names):
    """Display high-level overview of all strategies"""
    st.header("Strategy Overview")

    # Summary metrics in columns
    cols = st.columns(len(results))

    for idx, (strategy_key, result) in enumerate(results.items()):
        if result and 'roi' in result:
            with cols[idx]:
                st.subheader(strategy_names[strategy_key])

                roi = result.get('roi', 0)
                color = "positive" if roi > 0 else "negative"

                st.markdown(f"""
                <div class="metric-card">
                    <h3 class="{color}">{roi:.2f}%</h3>
                    <p>Return on Investment</p>
                </div>
                """, unsafe_allow_html=True)

                st.metric("Final Value", f"${result['final_value']:,.2f}")
                st.metric("Total Invested", f"${result['total_invested']:,.2f}")
                st.metric("Net Profit", f"${result['net_profit']:,.2f}")

                # Calculate and display XIRR
                xirr_value = MetricsCalculator.calculate_xirr(result)
                if xirr_value is not None:
                    st.metric("XIRR (Annual %)", f"{xirr_value:.2f}%")

                st.metric("Sharpe Ratio", f"{result['sharpe_ratio']:.2f}")
                st.metric("Max Drawdown", f"{result['max_drawdown']:.2f}%")

    # Tax Analysis Summary Box (if tax calculations are enabled)
    has_tax_data = any(result and 'tax_analysis' in result for result in results.values())

    if has_tax_data:
        st.markdown("---")
        st.subheader("💰 Tax Analysis Summary")

        tax_cols = st.columns(len([r for r in results.values() if r and 'tax_analysis' in r]))
        col_idx = 0

        for strategy_key, result in results.items():
            if result and 'tax_analysis' in result:
                with tax_cols[col_idx]:
                    st.markdown(f"**{strategy_names[strategy_key]}**")

                    # Pre-tax vs After-tax comparison
                    pre_tax_roi = result['roi']
                    after_tax_roi = result.get('after_tax_roi', 0)
                    tax_drag = result.get('tax_drag', 0)
                    cumulative_taxes = result.get('cumulative_taxes', 0)

                    # Effective tax rate
                    effective_rate = (cumulative_taxes / result['net_profit'] * 100) if result['net_profit'] > 0 else 0

                    # Color coding based on tax drag
                    drag_color = "#ef4444" if tax_drag > 10 else "#f59e0b" if tax_drag > 5 else "#10b981"

                    st.markdown(f"""
                    <div class="metric-card" style="border-left: 4px solid {drag_color};">
                        <h4 style="color: #f8fafc; margin-bottom: 12px;">Tax Impact</h4>
                        <div style="display: grid; gap: 8px;">
                            <div>
                                <span style="color: #94a3b8; font-size: 13px;">Pre-Tax ROI:</span>
                                <span style="color: #10b981; font-weight: 600; float: right;">{pre_tax_roi:.2f}%</span>
                            </div>
                            <div>
                                <span style="color: #94a3b8; font-size: 13px;">After-Tax ROI:</span>
                                <span style="color: #3b82f6; font-weight: 600; float: right;">{after_tax_roi:.2f}%</span>
                            </div>
                            <div style="border-top: 1px solid rgba(255,255,255,0.1); padding-top: 8px; margin-top: 4px;">
                                <span style="color: #94a3b8; font-size: 13px;">Tax Drag:</span>
                                <span style="color: {drag_color}; font-weight: 600; float: right;">-{tax_drag:.2f}%</span>
                            </div>
                            <div>
                                <span style="color: #94a3b8; font-size: 13px;">Total Taxes Paid:</span>
                                <span style="color: #ef4444; font-weight: 600; float: right;">${cumulative_taxes:,.0f}</span>
                            </div>
                            <div>
                                <span style="color: #94a3b8; font-size: 13px;">Effective Tax Rate:</span>
                                <span style="color: #f59e0b; font-weight: 600; float: right;">{effective_rate:.1f}%</span>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    # After-tax metrics
                    after_tax_final = result.get('after_tax_final_value', 0)
                    after_tax_xirr = result.get('after_tax_xirr', 0)

                    st.metric("After-Tax Final Value", f"${after_tax_final:,.2f}",
                             delta=f"-${cumulative_taxes:,.0f} in taxes",
                             delta_color="inverse")
                    st.metric("After-Tax XIRR", f"{after_tax_xirr:.2f}%")

                col_idx += 1

        st.markdown("---")

    # Combined equity curve
    st.subheader("Equity Curves Comparison")

    fig = go.Figure()

    # Track if we've added the invested line (only need to add once since it's the same for all)
    invested_line_added = False

    for strategy_key, result in results.items():
        if result and 'portfolio_history' in result:
            df = result['portfolio_history']

            # Add portfolio value line
            fig.add_trace(go.Scatter(
                x=df.index,
                y=df['Portfolio Value'],
                name=strategy_names[strategy_key],
                mode='lines',
                line=dict(width=2)
            ))

            # Add after-tax portfolio line if available
            if 'after_tax_portfolio' in result and result['after_tax_portfolio'] is not None:
                after_tax_df = result['after_tax_portfolio']
                if 'After-Tax Portfolio' in after_tax_df.columns:
                    fig.add_trace(go.Scatter(
                        x=after_tax_df.index,
                        y=after_tax_df['After-Tax Portfolio'],
                        name=f"{strategy_names[strategy_key]} (After-Tax)",
                        mode='lines',
                        line=dict(width=2, dash='dot'),
                        opacity=0.8
                    ))

            # Add invested amount line (only once)
            if not invested_line_added and 'Invested' in df.columns:
                fig.add_trace(go.Scatter(
                    x=df.index,
                    y=df['Invested'],
                    name='Total Invested',
                    mode='lines',
                    line=dict(width=2, dash='dash', color='gray'),
                    opacity=0.7
                ))
                invested_line_added = True

    fig.update_layout(
        title="Portfolio Value Over Time",
        xaxis_title="Date",
        yaxis_title="Portfolio Value ($)",
        height=500,
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
    )

    apply_dark_theme(fig)
    st.plotly_chart(fig, width='stretch')


def display_performance_metrics(results, strategy_names):
    """Display detailed performance metrics"""
    st.header("Detailed Performance Metrics")

    # Create comparison table
    metrics_data = []

    for strategy_key, result in results.items():
        if result:
            calc = MetricsCalculator()

            portfolio_values = result['portfolio_history']['Portfolio Value']
            returns = calc.calculate_returns(portfolio_values, result['total_invested'])
            risk_metrics = calc.calculate_risk_metrics(portfolio_values, returns)
            trade_stats = calc.calculate_trade_statistics(result.get('trades', []))
            xirr_value = calc.calculate_xirr(result)

            metric_dict = {
                'Strategy': strategy_names[strategy_key],
                'Total Return (%)': f"{result['roi']:.2f}",
                'Annualized Return (%)': f"{returns['annualized_return']:.2f}",
            }

            # Add XIRR if available
            if xirr_value is not None:
                metric_dict['XIRR (%)'] = f"{xirr_value:.2f}"

            metric_dict.update({
                'Volatility (%)': f"{risk_metrics['volatility']:.2f}",
                'Sharpe Ratio': f"{risk_metrics['sharpe_ratio']:.2f}",
                'Sortino Ratio': f"{risk_metrics['sortino_ratio']:.2f}",
                'Max Drawdown (%)': f"{risk_metrics['max_drawdown']:.2f}",
                'Calmar Ratio': f"{risk_metrics['calmar_ratio']:.2f}",
                'VaR 95% (%)': f"{risk_metrics['var_95']:.2f}",
                'Total Trades': trade_stats.get('total_trades', 0),
                'Win Rate (%)': f"{trade_stats.get('win_rate', 0):.2f}"
            })

            metrics_data.append(metric_dict)

    df_metrics = pd.DataFrame(metrics_data)
    st.dataframe(df_metrics, width='stretch', hide_index=True)

    # Monthly returns heatmap for each strategy
    for strategy_key, result in results.items():
        if result:
            st.subheader(f"{strategy_names[strategy_key]} - Monthly Returns Heatmap")

            portfolio_values = result['portfolio_history']['Portfolio Value']
            monthly_returns = portfolio_values.resample('ME').last().pct_change().dropna() * 100

            # Create pivot table for heatmap
            monthly_returns_df = monthly_returns.to_frame(name='Return')
            monthly_returns_df['Year'] = monthly_returns_df.index.year
            monthly_returns_df['Month'] = monthly_returns_df.index.month

            pivot = monthly_returns_df.pivot(index='Year', columns='Month', values='Return')

            fig = go.Figure(data=go.Heatmap(
                z=pivot.values,
                x=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                y=pivot.index,
                colorscale='RdYlGn',
                zmid=0,
                text=pivot.values,
                texttemplate='%{text:.1f}%',
                textfont={"size": 10},
                colorbar=dict(title="Return (%)")
            ))

            fig.update_layout(
                title="Monthly Returns (%)",
                xaxis_title="Month",
                yaxis_title="Year",
                height=300
            )

            apply_dark_theme(fig)
            st.plotly_chart(fig, width='stretch')


def display_comparative_analysis(results, strategy_names):
    """Display side-by-side comparisons"""
    st.header("Comparative Analysis")

    # Risk-Return Scatter
    st.subheader("Risk vs Return")

    scatter_data = []
    for strategy_key, result in results.items():
        if result:
            calc = MetricsCalculator()
            portfolio_values = result['portfolio_history']['Portfolio Value']
            returns = calc.calculate_returns(portfolio_values, result['total_invested'])
            risk_metrics = calc.calculate_risk_metrics(portfolio_values, returns)

            scatter_data.append({
                'Strategy': strategy_names[strategy_key],
                'Return': returns['annualized_return'],
                'Risk': risk_metrics['volatility'],
                'Sharpe': risk_metrics['sharpe_ratio']
            })

    df_scatter = pd.DataFrame(scatter_data)

    fig = px.scatter(
        df_scatter,
        x='Risk',
        y='Return',
        text='Strategy',
        size='Sharpe',
        color='Sharpe',
        color_continuous_scale='RdYlGn',
        title="Risk-Return Profile (Bubble size = Sharpe Ratio)"
    )

    fig.update_traces(textposition='top center', marker=dict(sizemode='diameter', sizeref=0.1))
    fig.update_layout(height=500, xaxis_title="Volatility (%)", yaxis_title="Annualized Return (%)")

    apply_dark_theme(fig)
    st.plotly_chart(fig, width='stretch')

    # Rolling performance comparison
    st.subheader("Rolling Performance (6-Month Window)")

    fig = make_subplots(rows=2, cols=1, subplot_titles=("Rolling Returns", "Rolling Sharpe Ratio"))

    for strategy_key, result in results.items():
        if result:
            portfolio_values = result['portfolio_history']['Portfolio Value']

            # Rolling returns (6-month)
            rolling_returns = portfolio_values.pct_change(126).rolling(21).mean() * 100

            fig.add_trace(
                go.Scatter(x=rolling_returns.index, y=rolling_returns, name=strategy_names[strategy_key], mode='lines'),
                row=1, col=1
            )

            # Rolling Sharpe (6-month)
            daily_returns = portfolio_values.pct_change()
            rolling_sharpe = (daily_returns.rolling(126).mean() / daily_returns.rolling(126).std()) * np.sqrt(252)

            fig.add_trace(
                go.Scatter(x=rolling_sharpe.index, y=rolling_sharpe, name=strategy_names[strategy_key], showlegend=False, mode='lines'),
                row=2, col=1
            )

    fig.update_xaxes(title_text="Date", row=2, col=1)
    fig.update_yaxes(title_text="Return (%)", row=1, col=1)
    fig.update_yaxes(title_text="Sharpe Ratio", row=2, col=1)
    fig.update_layout(height=600)

    apply_dark_theme(fig)
    st.plotly_chart(fig, width='stretch')


def display_trades(results, strategy_names):
    """Display detailed trade history for selected strategies"""
    st.header("Trade History")

    # Strategy selector
    strategy_options = list(results.keys())
    if not strategy_options:
        st.warning("No strategies available. Please run a backtest first.")
        return

    selected_strategy = st.selectbox(
        "Select Strategy to View Trades:",
        options=strategy_options,
        format_func=lambda x: strategy_names[x]
    )

    result = results[selected_strategy]

    if not result or 'trades' not in result or not result['trades']:
        st.info(f"No trades found for {strategy_names[selected_strategy]}")
        return

    trades = result['trades']

    # Build trades dataframe with enhanced information
    trade_records = []

    for i, trade in enumerate(trades):
        # Format date properly
        trade_date = trade.get('date', 'N/A')
        if trade_date != 'N/A':
            # Handle pandas Timestamp or datetime objects
            if hasattr(trade_date, 'strftime'):
                trade_date = trade_date.strftime('%Y-%m-%d')
            else:
                trade_date = str(trade_date)

        # Handle different trade types
        if trade['action'] == 'DEPOSIT':
            # Monthly investment deposit
            record = {
                'Date': trade_date,
                'Action': trade['action'],
                'Symbol': trade['symbol'],
                'Shares': '-',
                'Price': '-',
                'Total': f"${trade.get('cost', 0):,.2f}",
            }
        else:
            # Regular buy/sell trade
            record = {
                'Date': trade_date,
                'Action': trade['action'],
                'Symbol': trade['symbol'],
                'Shares': trade['shares'],
                'Price': f"${trade['price']:.2f}",
                'Total': f"${trade.get('cost', trade.get('proceeds', 0)):,.2f}",
            }

        # Add indicator information if available
        if 'indicator' in trade:
            record['Signal'] = trade['indicator']
        else:
            # Generate signal description based on action and symbol
            if trade['action'] == 'DEPOSIT':
                record['Signal'] = 'Monthly investment'
            elif trade['action'] == 'SELL' and trade['symbol'] == 'TQQQ':
                record['Signal'] = 'Risk-off: Switch to SHY'
            elif trade['action'] == 'BUY' and trade['symbol'] == 'TQQQ':
                record['Signal'] = 'Risk-on: Switch to TQQQ'
            else:
                record['Signal'] = f"{trade['action']} {trade['symbol']}"

        # Add portfolio value if available
        if 'portfolio_value' in trade:
            record['Portfolio Value'] = f"${trade['portfolio_value']:,.2f}"

        trade_records.append(record)

    # Add final portfolio value row
    if 'portfolio_history' in result and len(result['portfolio_history']) > 0:
        portfolio_history = result['portfolio_history']
        final_date = portfolio_history.index[-1]
        final_value = result['final_value']

        # Format final date
        if hasattr(final_date, 'strftime'):
            final_date_str = final_date.strftime('%Y-%m-%d')
        else:
            final_date_str = str(final_date)

        # Add a separator row showing current portfolio value
        final_record = {
            'Date': final_date_str,
            'Action': 'CURRENT',
            'Symbol': '-',
            'Shares': '-',
            'Price': '-',
            'Total': '-',
            'Signal': 'Current Portfolio Value',
            'Portfolio Value': f"${final_value:,.2f}"
        }
        trade_records.append(final_record)

    # Create DataFrame and reverse chronological order
    trades_df = pd.DataFrame(trade_records)
    trades_df = trades_df.iloc[::-1].reset_index(drop=True)

    # Display summary metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Trades", len(trades))
    with col2:
        buy_trades = len([t for t in trades if t['action'] == 'BUY'])
        st.metric("Buy Trades", buy_trades)
    with col3:
        sell_trades = len([t for t in trades if t['action'] == 'SELL'])
        st.metric("Sell Trades", sell_trades)
    with col4:
        tqqq_trades = len([t for t in trades if t['symbol'] == 'TQQQ'])
        st.metric("TQQQ Trades", tqqq_trades)

    # Display trades table
    st.subheader("Trade Details")
    st.dataframe(
        trades_df,
        use_container_width=True,
        hide_index=True,
        height=600
    )

    # Download button for trades
    csv = trades_df.to_csv(index=False)
    st.download_button(
        label="📥 Download Trades as CSV",
        data=csv,
        file_name=f"{selected_strategy}_trades.csv",
        mime="text/csv"
    )


def display_market_regimes(results, strategy_names, start_date, end_date):
    """Analyze performance during bull and bear markets"""
    st.header("Performance During Market Regimes")

    # Identify market regimes with error handling
    try:
        regimes = MetricsCalculator.identify_market_regimes(
            'SPY',
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d")
        )
    except Exception as e:
        st.error(f"Error identifying market regimes: {str(e)}")
        st.info("Market regime analysis requires SPY data. This feature will be skipped.")
        return

    if not regimes:
        st.warning("Unable to identify market regimes for the selected period. Not enough data or no clear regimes detected.")
        return

    # Display regime periods
    st.subheader("Market Regime Periods")

    regime_data = []
    for regime in regimes:
        regime_data.append({
            'Start': regime['start'].strftime('%Y-%m-%d'),
            'End': regime['end'].strftime('%Y-%m-%d'),
            'Regime': regime['regime'],
            'Duration (Days)': (regime['end'] - regime['start']).days
        })

    st.dataframe(pd.DataFrame(regime_data), width='stretch', hide_index=True)

    # Calculate performance in each regime
    st.subheader("Strategy Performance by Market Regime")

    performance_data = []

    for strategy_key, result in results.items():
        if result:
            portfolio_values = result['portfolio_history']['Portfolio Value']

            for regime in regimes:
                mask = (portfolio_values.index >= regime['start']) & (portfolio_values.index <= regime['end'])
                regime_values = portfolio_values[mask]

                if len(regime_values) > 1:
                    regime_return = ((regime_values.iloc[-1] / regime_values.iloc[0]) - 1) * 100

                    performance_data.append({
                        'Strategy': strategy_names[strategy_key],
                        'Regime': regime['regime'],
                        'Start': regime['start'].strftime('%Y-%m-%d'),
                        'End': regime['end'].strftime('%Y-%m-%d'),
                        'Return (%)': f"{regime_return:.2f}"
                    })

    df_performance = pd.DataFrame(performance_data)

    # Group by strategy and regime
    st.dataframe(df_performance, width='stretch', hide_index=True)

    # Visualization
    fig = px.bar(
        df_performance,
        x='Strategy',
        y='Return (%)',
        color='Regime',
        barmode='group',
        title="Returns by Market Regime",
        color_discrete_map={'Bull': '#10b981', 'Bear': '#ef4444'}
    )

    apply_dark_theme(fig)
    st.plotly_chart(fig, width='stretch')


def display_custom_investment_comparison(selected_strategies, strategy_names, start_date, end_date):
    """Display comparison with user's actual investment history"""
    st.header("Your Investment History Analysis")

    st.info("""
    📊 This section shows how each strategy performs using your **actual investment schedule**
    (88 transactions from Feb 2022 to Oct 2025) compared to the standard DCA approach.
    """)

    # Check if we have custom investment data
    try:
        from custom_investment_backtest import INVESTMENT_HISTORY

        # Show investment summary
        st.subheader("Your Investment Schedule")

        deposits = sum(amt for _, amt in INVESTMENT_HISTORY if amt > 0)
        withdrawals = sum(abs(amt) for _, amt in INVESTMENT_HISTORY if amt < 0)
        net = deposits - withdrawals

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Deposits", f"${deposits:,.0f}")
        with col2:
            st.metric("Total Withdrawals", f"${withdrawals:,.0f}")
        with col3:
            st.metric("Net Invested", f"${net:,.0f}")
        with col4:
            st.metric("Transactions", len(INVESTMENT_HISTORY))

        # Filter supported strategies (TQQQ-based only)
        supported_strategies = [s for s in selected_strategies if s in ['tqqq_tactical', 'tqqq_self_signal_fast', 'tqqq_self_signal_stable', 'tqqq_buy_hold']]

        if not supported_strategies:
            st.warning("Please select at least one TQQQ-based strategy to see results with your investment history.")
            return

        # Run custom schedule backtests
        st.subheader("Strategy Performance with Your Investment Schedule")

        custom_results = {}

        with st.spinner("Running backtests with your investment schedule..."):
            for strategy_key in supported_strategies:
                result = run_strategy_with_custom_schedule(
                    strategy_key,
                    start_date.strftime("%Y-%m-%d"),
                    end_date.strftime("%Y-%m-%d")
                )
                if result:
                    custom_results[strategy_key] = result

        if not custom_results:
            st.error("Unable to run backtests with your investment schedule. Please check the date range.")
            return

        # Display metrics comparison
        st.subheader("Performance Comparison: Standard DCA vs Your Schedule")

        comparison_data = []

        for strategy_key in supported_strategies:
            if strategy_key in custom_results and strategy_key in st.session_state.results:
                std_result = st.session_state.results[strategy_key]
                custom_result = custom_results[strategy_key]

                # Calculate XIRR for both
                std_xirr = MetricsCalculator.calculate_xirr(std_result)
                custom_xirr = MetricsCalculator.calculate_xirr(custom_result)

                std_dict = {
                    'Strategy': strategy_names[strategy_key],
                    'Approach': 'Standard DCA',
                    'Net Invested': f"${std_result['total_invested']:,.0f}",
                    'Final Value': f"${std_result['final_value']:,.0f}",
                    'ROI (%)': f"{std_result['roi']:.2f}",
                }
                if std_xirr is not None:
                    std_dict['XIRR (%)'] = f"{std_xirr:.2f}"

                std_dict.update({
                    'Sharpe': f"{std_result['sharpe_ratio']:.2f}",
                    'Max DD (%)': f"{std_result['max_drawdown']:.2f}"
                })
                comparison_data.append(std_dict)

                custom_dict = {
                    'Strategy': strategy_names[strategy_key],
                    'Approach': 'Your Schedule',
                    'Net Invested': f"${custom_result['net_invested']:,.0f}",
                    'Final Value': f"${custom_result['final_value']:,.0f}",
                    'ROI (%)': f"{custom_result['roi']:.2f}",
                }
                if custom_xirr is not None:
                    custom_dict['XIRR (%)'] = f"{custom_xirr:.2f}"

                custom_dict.update({
                    'Sharpe': f"{custom_result['sharpe_ratio']:.2f}",
                    'Max DD (%)': f"{custom_result['max_drawdown']:.2f}"
                })
                comparison_data.append(custom_dict)

        if comparison_data:
            df_comparison = pd.DataFrame(comparison_data)
            st.dataframe(df_comparison, width='stretch', hide_index=True)

        # Equity curves comparison
        st.subheader("Portfolio Value Over Time: Standard DCA vs Your Schedule")

        for strategy_key in supported_strategies:
            if strategy_key in custom_results and strategy_key in st.session_state.results:
                st.markdown(f"### {strategy_names[strategy_key]}")

                fig = go.Figure()

                # Standard DCA
                std_result = st.session_state.results[strategy_key]
                std_portfolio = std_result['portfolio_history']
                fig.add_trace(go.Scatter(
                    x=std_portfolio.index,
                    y=std_portfolio['Portfolio Value'],
                    name='Standard DCA',
                    mode='lines',
                    line=dict(width=2, dash='dash')
                ))

                # Your schedule
                custom_result = custom_results[strategy_key]
                custom_portfolio = custom_result['portfolio_history']
                fig.add_trace(go.Scatter(
                    x=custom_portfolio.index,
                    y=custom_portfolio['Portfolio Value'],
                    name='Your Investment Schedule',
                    mode='lines',
                    line=dict(width=3)
                ))

                fig.update_layout(
                    title=f"{strategy_names[strategy_key]} - Comparison",
                    xaxis_title="Date",
                    yaxis_title="Portfolio Value ($)",
                    height=400,
                    legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
                )

                apply_dark_theme(fig)
                st.plotly_chart(fig, width='stretch')

                # Show key insights
                roi_diff = custom_result['roi'] - std_result['roi']
                value_diff = custom_result['final_value'] - std_result['final_value']
                dd_diff = custom_result['max_drawdown'] - std_result['max_drawdown']

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(
                        "ROI Difference",
                        f"{roi_diff:+.2f}%",
                        delta=f"{roi_diff:+.2f}%",
                        delta_color="normal"
                    )
                with col2:
                    st.metric(
                        "Value Difference",
                        f"${value_diff:+,.0f}",
                        delta=f"${value_diff:+,.0f}",
                        delta_color="normal"
                    )
                with col3:
                    st.metric(
                        "Max DD Difference",
                        f"{dd_diff:+.2f}%",
                        delta=f"{dd_diff:+.2f}%",
                        delta_color="inverse"
                    )

                st.markdown("---")

    except ImportError:
        st.error("Unable to load your investment history. Make sure custom_investment_backtest.py is available.")
    except Exception as e:
        st.error(f"Error running custom investment analysis: {str(e)}")


def display_optimization(results, strategy_names):
    """Display optimization insights and suggestions"""
    st.header("Optimization Insights")

    st.info("🔧 Feature Coming Soon: Parameter optimization, Monte Carlo simulation, and scenario analysis")

    for strategy_key, result in results.items():
        if result:
            st.subheader(f"{strategy_names[strategy_key]} - Recommendations")

            roi = result['roi']
            sharpe = result['sharpe_ratio']
            max_dd = result['max_drawdown']

            recommendations = []

            if sharpe < 1.0:
                recommendations.append("⚠️ Consider adjusting strategy parameters to improve risk-adjusted returns (Sharpe < 1.0)")

            if abs(max_dd) > 30:
                recommendations.append("⚠️ High maximum drawdown detected. Consider adding stop-loss or position sizing rules")

            if result['num_trades'] < 5:
                recommendations.append("ℹ️ Low trading frequency. Strategy may benefit from more dynamic signals")

            if not recommendations:
                recommendations.append("✅ Strategy shows good performance characteristics!")

            for rec in recommendations:
                st.write(rec)


def display_strategy_deep_dive(results, strategy_names):
    """
    Comprehensive strategy analysis combining quantitative metrics with qualitative insights
    """
    st.markdown("### 🔬 Strategy Deep Dive")
    st.markdown("*Professional analysis combining real backtest data with market context*")

    # Strategy selector
    strategy_options = [s for s in results.keys() if s in strategy_names]
    if not strategy_options:
        st.warning("No strategy results available. Please run a backtest first.")
        return

    selected_strategy = st.selectbox(
        "Select Strategy for Deep Dive:",
        options=strategy_options,
        format_func=lambda x: strategy_names[x],
        key="deep_dive_selector"
    )

    result = results[selected_strategy]
    bt = result.get('backtest')

    if not bt:
        st.warning("Detailed backtest data not available for this strategy.")
        return

    # Parse strategy code to extract rules
    strategy_info = _parse_strategy_code(selected_strategy)

    st.markdown("---")

    # === SECTION 1: EXECUTIVE SUMMARY ===
    st.markdown("## 📋 Executive Summary")

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown(f"**Strategy:** {strategy_names[selected_strategy]}")
        st.markdown(f"**Philosophy:** {strategy_info['philosophy']}")
        st.markdown(f"**Market Environment:** {strategy_info['market_environment']}")

    with col2:
        # Quick verdict box
        sharpe = result.get('sharpe_ratio', 0)
        roi = result.get('roi', 0)

        if sharpe > 1.5 and roi > 50:
            verdict = "🟢 Strong"
            verdict_color = "#28a745"
        elif sharpe > 1.0 and roi > 20:
            verdict = "🟡 Moderate"
            verdict_color = "#ffc107"
        else:
            verdict = "🔴 Weak"
            verdict_color = "#dc3545"

        st.markdown(f"""
        <div style="padding: 20px; background-color: {verdict_color}22; border-left: 4px solid {verdict_color}; border-radius: 5px;">
            <h4 style="margin: 0; color: {verdict_color};">Overall Assessment</h4>
            <h2 style="margin: 10px 0 0 0;">{verdict}</h2>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # === SECTION 2: TECHNICAL ARCHITECTURE ===
    st.markdown("## ⚙️ Technical Architecture")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🟢 Entry Rules")
        st.markdown('<div style="background-color: #28a74511; padding: 15px; border-radius: 5px; border-left: 3px solid #28a745;">', unsafe_allow_html=True)
        for rule in strategy_info['entry_rules']:
            st.markdown(f"• {rule}")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown("### 🔴 Exit Rules")
        st.markdown('<div style="background-color: #dc354511; padding: 15px; border-radius: 5px; border-left: 3px solid #dc3545;">', unsafe_allow_html=True)
        for rule in strategy_info['exit_rules']:
            st.markdown(f"• {rule}")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # === SECTION 3: STATISTICAL PERFORMANCE ===
    st.markdown("## 📊 Statistical Performance Analysis")

    # Calculate additional metrics
    portfolio_df = result.get('portfolio_history', pd.DataFrame())

    # CAGR calculation
    if not portfolio_df.empty and 'Portfolio Value' in portfolio_df.columns:
        start_val = portfolio_df['Portfolio Value'].iloc[0]
        end_val = portfolio_df['Portfolio Value'].iloc[-1]
        days = (portfolio_df.index[-1] - portfolio_df.index[0]).days
        years = days / 365.25
        cagr = ((end_val / start_val) ** (1 / years) - 1) * 100 if years > 0 else 0
    else:
        cagr = 0

    # Sortino Ratio (downside deviation)
    if not portfolio_df.empty and 'Daily Return' in portfolio_df.columns:
        returns = portfolio_df['Daily Return'].dropna()
        downside_returns = returns[returns < 0]
        downside_std = downside_returns.std()
        sortino = (returns.mean() * np.sqrt(252) / downside_std) if downside_std > 0 else 0
    else:
        sortino = 0

    # Win rate and risk/reward from trades
    trades = bt.trades if hasattr(bt, 'trades') else []
    buy_sell_pairs = _calculate_trade_metrics(trades)
    win_rate = buy_sell_pairs['win_rate']
    avg_win = buy_sell_pairs['avg_win']
    avg_loss = buy_sell_pairs['avg_loss']
    risk_reward = abs(avg_win / avg_loss) if avg_loss != 0 else 0

    # Recovery Factor
    max_dd = abs(result.get('max_drawdown', 0))
    recovery_factor = result.get('roi', 0) / max_dd if max_dd > 0 else 0

    # Display metrics in columns
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("CAGR", f"{cagr:.1f}%")
        st.metric("Sharpe Ratio", f"{result.get('sharpe_ratio', 0):.2f}")

    with col2:
        st.metric("Sortino Ratio", f"{sortino:.2f}")
        st.metric("Max Drawdown", f"{result.get('max_drawdown', 0):.1f}%")

    with col3:
        st.metric("Recovery Factor", f"{recovery_factor:.2f}")
        st.metric("Win Rate", f"{win_rate:.1f}%")

    with col4:
        st.metric("Risk/Reward", f"{risk_reward:.2f}")
        st.metric("Total Trades", f"{result.get('num_trades', 0)}")

    # Equity Curve
    st.markdown("### 📈 Equity Curve")
    if not portfolio_df.empty:
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=portfolio_df.index,
            y=portfolio_df['Portfolio Value'],
            name='Portfolio Value',
            line=dict(color='#2E86AB', width=2),
            fill='tozeroy',
            fillcolor='rgba(46, 134, 171, 0.1)'
        ))

        if 'Invested' in portfolio_df.columns:
            fig.add_trace(go.Scatter(
                x=portfolio_df.index,
                y=portfolio_df['Invested'],
                name='Total Invested',
                line=dict(color='#A23B72', width=2, dash='dash')
            ))

        fig.update_layout(
            title="Portfolio Growth Over Time",
            xaxis_title="Date",
            yaxis_title="Value ($)",
            hovermode='x unified',
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div style="background-color: #f8f9fa; padding: 10px; border-radius: 5px; font-size: 0.9em;">
        <b>Interpretation:</b> The equity curve shows portfolio growth trajectory. Smooth upward curves indicate consistent performance.
        Sharp drops indicate drawdown events. The distance between portfolio value and invested amount shows profit/loss.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Equity curve data not available")

    # Monthly Returns Heatmap
    st.markdown("### 📅 Monthly Returns Heatmap")
    if not portfolio_df.empty and 'Portfolio Value' in portfolio_df.columns:
        monthly_returns = portfolio_df['Portfolio Value'].resample('M').last().pct_change() * 100
        monthly_returns_pivot = _create_monthly_heatmap_data(monthly_returns)

        if not monthly_returns_pivot.empty:
            fig = go.Figure(data=go.Heatmap(
                z=monthly_returns_pivot.values,
                x=monthly_returns_pivot.columns,
                y=monthly_returns_pivot.index,
                colorscale='RdYlGn',
                zmid=0,
                text=monthly_returns_pivot.values,
                texttemplate='%{text:.1f}%',
                textfont={"size": 10},
                colorbar=dict(title="Return %")
            ))

            fig.update_layout(
                title="Monthly Returns by Year",
                xaxis_title="Month",
                yaxis_title="Year",
                height=300
            )

            st.plotly_chart(fig, use_container_width=True)

            st.markdown("""
            <div style="background-color: #f8f9fa; padding: 10px; border-radius: 5px; font-size: 0.9em;">
            <b>Interpretation:</b> Green = Positive returns, Red = Negative returns.
            Look for consistent green months (strategy works) and clusters of red (vulnerable periods).
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("Insufficient data for monthly heatmap")
    else:
        st.info("Monthly returns heatmap not available")

    st.markdown("---")

    # === SECTION 4: BULL CASE ===
    st.markdown("## 🟢 The Bull Case: Why This Works")

    bull_points = _analyze_bull_case(selected_strategy, result, trades, portfolio_df)

    st.markdown('<div style="background-color: #28a74508; padding: 20px; border-radius: 8px; border: 2px solid #28a745;">', unsafe_allow_html=True)
    for point in bull_points:
        st.markdown(f"### ✅ {point['title']}")
        st.markdown(point['description'])
        if point.get('evidence'):
            st.markdown(f"*Evidence: {point['evidence']}*")
        st.markdown("")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # === SECTION 5: BEAR CASE / PRE-MORTEM ===
    st.markdown("## 🔴 The Bear Case: How This Fails")

    bear_points = _analyze_bear_case(selected_strategy, result, trades, portfolio_df)

    st.markdown('<div style="background-color: #dc354508; padding: 20px; border-radius: 8px; border: 2px solid #dc3545;">', unsafe_allow_html=True)
    for point in bear_points:
        st.markdown(f"### ⚠️ {point['title']}")
        st.markdown(point['description'])
        if point.get('evidence'):
            st.markdown(f"*Evidence: {point['evidence']}*")
        st.markdown("")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # === SECTION 6: PARAMETER SENSITIVITY ===
    st.markdown("## 🎯 Parameter Robustness")

    sensitivity_analysis = _analyze_parameter_sensitivity(selected_strategy, result)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Curve Fitting Risk")
        risk_level = sensitivity_analysis['curve_fit_risk']
        risk_color = {"Low": "#28a745", "Medium": "#ffc107", "High": "#dc3545"}[risk_level]

        st.markdown(f"""
        <div style="padding: 15px; background-color: {risk_color}22; border-left: 4px solid {risk_color}; border-radius: 5px;">
            <h3 style="margin: 0; color: {risk_color};">{risk_level} Risk</h3>
            <p style="margin: 10px 0 0 0;">{sensitivity_analysis['curve_fit_explanation']}</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("### Strategy Robustness")
        robustness = sensitivity_analysis['robustness']
        robust_color = {"Robust": "#28a745", "Moderate": "#ffc107", "Fragile": "#dc3545"}[robustness]

        st.markdown(f"""
        <div style="padding: 15px; background-color: {robust_color}22; border-left: 4px solid {robust_color}; border-radius: 5px;">
            <h3 style="margin: 0; color: {robust_color};">{robustness}</h3>
            <p style="margin: 10px 0 0 0;">{sensitivity_analysis['robustness_explanation']}</p>
        </div>
        """, unsafe_allow_html=True)

    # === SECTION 7: TAX IMPACT ANALYSIS ===
    if 'tax_analysis' in result and result['tax_analysis']:
        st.markdown("---")
        st.markdown("## 💰 Tax Impact Analysis")
        st.markdown("*California resident with 32% short-term / 15% long-term federal rates + 9.3% state tax*")

        tax_analysis = result['tax_analysis']

        # Overview metrics
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("### Pre-Tax Performance")
            st.metric("Total Return", f"{result.get('roi', 0):.2f}%")
            st.metric("CAGR", f"{cagr:.2f}%")
            st.metric("Final Value", f"${result.get('final_value', 0):,.0f}")

        with col2:
            st.markdown("### After-Tax Performance")
            after_tax_roi = result.get('after_tax_roi', 0)
            after_tax_xirr = result.get('after_tax_xirr', 0)
            after_tax_final = result.get('after_tax_final_value', 0)

            st.metric("Total Return", f"{after_tax_roi:.2f}%",
                     delta=f"{after_tax_roi - result.get('roi', 0):.2f}%",
                     delta_color="normal")
            st.metric("XIRR", f"{after_tax_xirr:.2f}%",
                     help="Extended Internal Rate of Return - accounts for timing of all cash flows including monthly contributions and tax payments")
            st.metric("Final Value", f"${after_tax_final:,.0f}",
                     delta=f"-${result.get('cumulative_taxes', 0):,.0f}",
                     delta_color="inverse")

        with col3:
            st.markdown("### Tax Burden")
            cumulative_taxes = result.get('cumulative_taxes', 0)
            tax_drag = result.get('tax_drag', 0)
            effective_rate = (cumulative_taxes / result['net_profit'] * 100) if result.get('net_profit', 0) > 0 else 0

            st.metric("Total Taxes Paid", f"${cumulative_taxes:,.0f}")
            st.metric("Tax Drag", f"{tax_drag:.2f}%")
            st.metric("Effective Tax Rate", f"{effective_rate:.1f}%")

        # Year-by-year tax report
        st.markdown("### 📊 Year-by-Year Tax Report")

        annual_taxes = tax_analysis.get('annual_taxes', {})
        if annual_taxes:
            tax_table_data = []

            for year in sorted(annual_taxes.keys()):
                year_data = annual_taxes[year]

                # Calculate net gains after harvesting
                net_short_term = year_data['short_term_gains'] - year_data['short_term_losses']
                net_long_term = year_data['long_term_gains'] - year_data['long_term_losses']

                # Apply tax-loss harvesting
                st_for_calc = net_short_term
                lt_for_calc = net_long_term

                if net_short_term < 0 and net_long_term > 0:
                    offset = min(abs(net_short_term), net_long_term)
                    lt_for_calc -= offset
                    st_for_calc += offset
                elif net_long_term < 0 and net_short_term > 0:
                    offset = min(abs(net_long_term), net_short_term)
                    st_for_calc -= offset
                    lt_for_calc += offset

                tax_table_data.append({
                    'Year': year,
                    'Short-Term Gains': f"${year_data['short_term_gains']:,.0f}",
                    'Short-Term Losses': f"${year_data['short_term_losses']:,.0f}",
                    'Net Short-Term': f"${st_for_calc:,.0f}",
                    'Long-Term Gains': f"${year_data['long_term_gains']:,.0f}",
                    'Long-Term Losses': f"${year_data['long_term_losses']:,.0f}",
                    'Net Long-Term': f"${lt_for_calc:,.0f}",
                    'Taxes Owed': f"${year_data['taxes']:,.0f}"
                })

            tax_df = pd.DataFrame(tax_table_data)
            st.dataframe(tax_df, use_container_width=True, hide_index=True)

            st.markdown("""
            <div style="background-color: rgba(102, 126, 234, 0.1); padding: 12px; border-radius: 5px; font-size: 0.9em; margin-top: 10px;">
            <b>💡 Tax-Loss Harvesting Applied:</b> Short-term losses offset long-term gains and vice versa to minimize tax liability.
            Taxes are paid annually on March 15 by selling portfolio shares.
            </div>
            """, unsafe_allow_html=True)

        # Pre-tax vs After-tax comparison chart
        st.markdown("### 📈 Pre-Tax vs After-Tax Portfolio Comparison")

        if 'after_tax_portfolio' in result and result['after_tax_portfolio'] is not None:
            after_tax_df = result['after_tax_portfolio']

            fig = go.Figure()

            # Pre-tax portfolio
            fig.add_trace(go.Scatter(
                x=after_tax_df.index,
                y=after_tax_df['Portfolio Value'],
                name='Pre-Tax Portfolio',
                line=dict(color='#10b981', width=2.5),
                fill='tozeroy',
                fillcolor='rgba(16, 185, 129, 0.1)'
            ))

            # After-tax portfolio
            if 'After-Tax Portfolio' in after_tax_df.columns:
                fig.add_trace(go.Scatter(
                    x=after_tax_df.index,
                    y=after_tax_df['After-Tax Portfolio'],
                    name='After-Tax Portfolio',
                    line=dict(color='#3b82f6', width=2.5),
                    fill='tozeroy',
                    fillcolor='rgba(59, 130, 246, 0.1)'
                ))

                # Tax drag (difference)
                tax_drag_values = after_tax_df['Portfolio Value'] - after_tax_df['After-Tax Portfolio']
                fig.add_trace(go.Scatter(
                    x=after_tax_df.index,
                    y=tax_drag_values,
                    name='Cumulative Taxes',
                    line=dict(color='#ef4444', width=1.5, dash='dot'),
                    fill='tozeroy',
                    fillcolor='rgba(239, 68, 68, 0.15)'
                ))

            # Total invested line
            if 'Invested' in after_tax_df.columns:
                fig.add_trace(go.Scatter(
                    x=after_tax_df.index,
                    y=after_tax_df['Invested'],
                    name='Total Invested',
                    line=dict(color='#6b7280', width=2, dash='dash'),
                    opacity=0.6
                ))

            fig.update_layout(
                title="Tax Impact on Portfolio Growth",
                xaxis_title="Date",
                yaxis_title="Value ($)",
                hovermode='x unified',
                height=450,
                legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
            )

            apply_dark_theme(fig)
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("""
            <div style="background-color: #f8f9fa; padding: 10px; border-radius: 5px; font-size: 0.9em;">
            <b>Interpretation:</b> The gap between green (pre-tax) and blue (after-tax) lines shows tax drag over time.
            Red shaded area represents cumulative taxes paid. Notice how the gap widens on March 15 each year when taxes are paid.
            </div>
            """, unsafe_allow_html=True)

        # Tax optimization insights
        st.markdown("### 🎯 Tax Optimization Insights")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 🟢 What's Working")
            st.markdown('<div style="background-color: #28a74508; padding: 15px; border-radius: 5px; border-left: 3px solid #28a745;">', unsafe_allow_html=True)

            # Calculate tax efficiency metrics
            total_gains = tax_analysis.get('total_gains', 0)
            total_taxes = tax_analysis.get('total_taxes', 0)

            # Check holding periods
            long_term_gains = sum(year_data.get('long_term_gains', 0) for year_data in annual_taxes.values())
            short_term_gains = sum(year_data.get('short_term_gains', 0) for year_data in annual_taxes.values())
            total_gain_events = long_term_gains + short_term_gains
            lt_percentage = 0

            if total_gain_events > 0:
                lt_percentage = (long_term_gains / total_gain_events * 100)
                if lt_percentage > 60:
                    st.markdown(f"• **Good holding period discipline**: {lt_percentage:.0f}% of gains are long-term (taxed at lower 15% rate)")

            # Tax-loss harvesting effectiveness
            total_losses = sum(year_data.get('short_term_losses', 0) + year_data.get('long_term_losses', 0)
                             for year_data in annual_taxes.values())
            if total_losses > 0:
                st.markdown(f"• **Tax-loss harvesting active**: ${total_losses:,.0f} in losses harvested to offset gains")

            if effective_rate < 25:
                st.markdown(f"• **Efficient tax rate**: {effective_rate:.1f}% effective rate vs 32-41.3% max rate")

            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown("#### 🔴 Potential Improvements")
            st.markdown('<div style="background-color: #dc354508; padding: 15px; border-radius: 5px; border-left: 3px solid #dc3545;">', unsafe_allow_html=True)

            if total_gain_events > 0 and lt_percentage < 40:
                st.markdown(f"• **Too much short-term trading**: {100-lt_percentage:.0f}% of gains taxed at 32% short-term rate")

            if tax_drag > 15:
                st.markdown(f"• **High tax drag**: {tax_drag:.1f}% reduction from taxes significantly impacts returns")

            # Check for concentrated tax years
            max_year_tax = max(year_data['taxes'] for year_data in annual_taxes.values()) if annual_taxes else 0
            avg_year_tax = sum(year_data['taxes'] for year_data in annual_taxes.values()) / len(annual_taxes) if annual_taxes else 0

            if max_year_tax > avg_year_tax * 2:
                st.markdown(f"• **Uneven tax distribution**: Consider spreading gains across years to avoid bracket creep")

            st.markdown(f"• **Consider tax-advantaged accounts**: IRA/401k could eliminate this {tax_drag:.1f}% drag")

            st.markdown('</div>', unsafe_allow_html=True)


def _parse_strategy_code(strategy_key):
    """Parse strategy file to extract entry/exit rules and philosophy"""

    strategy_profiles = {
        'tqqq_buy_hold': {
            'philosophy': 'Buy and Hold / DCA',
            'market_environment': 'Long-term bull markets with periodic volatility',
            'entry_rules': [
                'Buy TQQQ on every trading day with available cash',
                'Dollar-cost average with monthly deposits',
                'No market timing - always fully invested'
            ],
            'exit_rules': [
                'No exit rules - hold indefinitely',
                'Rebalancing only on deposits'
            ]
        },
        'tqqq_tactical': {
            'philosophy': 'Trend Following (QQQ-based signals)',
            'market_environment': 'Markets with clear directional trends',
            'entry_rules': [
                'BUY TQQQ when QQQ open > 100-day MA (strong uptrend)',
                'BUY TQQQ when QQQ open > 20-day MA but < 100-day MA (recovering)',
                'Switch from SHY to TQQQ on bullish crossover'
            ],
            'exit_rules': [
                'SELL TQQQ when QQQ < both 20-day and 100-day MAs',
                'Switch to SHY (defensive) during bearish regime',
                'Full position switches - no partial exits'
            ]
        },
        'tqqq_self_signal_fast': {
            'philosophy': 'Self-Signal Trend Following (Fast)',
            'market_environment': 'Volatile markets with frequent trend changes',
            'entry_rules': [
                'BUY TQQQ when TQQQ price crosses above its 20-day MA',
                'Monthly DCA invested immediately into current position',
                'Faster response to trend reversals'
            ],
            'exit_rules': [
                'SELL TQQQ when price drops below 50-day MA',
                'Switch to SHY for capital preservation',
                '20-50 MA buffer zone reduces whipsaws'
            ]
        },
        'tqqq_self_signal_stable': {
            'philosophy': 'Self-Signal Trend Following (Stable)',
            'market_environment': 'Trending markets with sustained moves',
            'entry_rules': [
                'BUY TQQQ when TQQQ price crosses above its 20-day MA',
                'Monthly DCA invested immediately into current position',
                'More patient entry than fast version'
            ],
            'exit_rules': [
                'SELL TQQQ when price drops below 100-day MA',
                'Switch to SHY for capital preservation',
                '20-100 MA buffer zone for fewer trades'
            ]
        },
        'spy_buy_hold': {
            'philosophy': 'Buy and Hold / DCA (SPY)',
            'market_environment': 'Long-term diversified equity exposure',
            'entry_rules': [
                'Buy SPY on every trading day with available cash',
                'Dollar-cost average with monthly deposits'
            ],
            'exit_rules': [
                'No exit rules - hold indefinitely'
            ]
        }
    }

    return strategy_profiles.get(strategy_key, {
        'philosophy': 'Custom Strategy',
        'market_environment': 'Varies based on implementation',
        'entry_rules': ['See strategy code for details'],
        'exit_rules': ['See strategy code for details']
    })


def _calculate_trade_metrics(trades):
    """Calculate win rate and average win/loss from trade history"""
    buy_prices = {}
    wins = []
    losses = []

    for trade in trades:
        if trade['action'] == 'BUY' and trade['symbol'] in ['TQQQ', 'SPY']:
            buy_prices[trade['symbol']] = trade['price']
        elif trade['action'] == 'SELL' and trade['symbol'] in buy_prices:
            buy_price = buy_prices[trade['symbol']]
            sell_price = trade['price']
            pnl_pct = ((sell_price - buy_price) / buy_price) * 100

            if pnl_pct > 0:
                wins.append(pnl_pct)
            else:
                losses.append(pnl_pct)

    win_rate = (len(wins) / (len(wins) + len(losses)) * 100) if (wins or losses) else 0
    avg_win = np.mean(wins) if wins else 0
    avg_loss = np.mean(losses) if losses else 0

    return {
        'win_rate': win_rate,
        'avg_win': avg_win,
        'avg_loss': avg_loss
    }


def _create_monthly_heatmap_data(monthly_returns):
    """Convert monthly returns to pivot table for heatmap"""
    df = monthly_returns.to_frame('Return')
    df['Year'] = df.index.year
    df['Month'] = df.index.month

    # Create pivot table
    pivot = df.pivot_table(values='Return', index='Year', columns='Month', aggfunc='first')

    # Rename columns to month names
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    pivot.columns = [month_names[m-1] for m in pivot.columns]

    return pivot


def _analyze_bull_case(strategy_key, result, trades, portfolio_df):
    """Generate bull case analysis based on actual data"""
    bull_points = []

    sharpe = result.get('sharpe_ratio', 0)
    roi = result.get('roi', 0)
    max_dd = result.get('max_drawdown', 0)

    # Common strengths
    if sharpe > 1.0:
        bull_points.append({
            'title': 'Strong Risk-Adjusted Returns',
            'description': f'Sharpe ratio of {sharpe:.2f} indicates returns are well-compensated for risk taken. This is above the 1.0 threshold considered "good" by institutional standards.',
            'evidence': f'Sharpe: {sharpe:.2f} (>1.0 target)'
        })

    if roi > 30:
        bull_points.append({
            'title': 'Significant Absolute Returns',
            'description': f'Total ROI of {roi:.1f}% demonstrates the strategy can generate substantial wealth over the backtest period.',
            'evidence': f'ROI: {roi:.1f}%'
        })

    # Strategy-specific advantages
    if 'tqqq' in strategy_key:
        bull_points.append({
            'title': 'Leveraged Upside Exposure',
            'description': 'TQQQ provides 3x exposure to NASDAQ-100, amplifying gains during tech bull markets. The 2020-2021 tech rally and 2023 AI boom demonstrate this leverage advantage.',
            'evidence': 'Historical TQQQ outperformance in trending markets'
        })

    if 'tactical' in strategy_key or 'signal' in strategy_key:
        # Analyze defensive positions
        shy_trades = [t for t in trades if t.get('symbol') == 'SHY']
        if shy_trades:
            bull_points.append({
                'title': 'Defensive Risk Management',
                'description': 'Strategy actively rotates to SHY (Treasury bonds) during unfavorable conditions, preserving capital during drawdowns. This tactical allocation reduces left-tail risk.',
                'evidence': f'Switched to defensive SHY position {len(shy_trades)} times'
            })

    if 'self_signal' in strategy_key:
        bull_points.append({
            'title': 'Self-Referential Signal Advantage',
            'description': 'Using TQQQ\'s own moving averages (not QQQ) captures TQQQ-specific momentum and volatility patterns. This can lead to earlier exits during TQQQ-specific crashes.',
            'evidence': 'Direct TQQQ price action monitoring'
        })

    if 'buy_hold' in strategy_key:
        bull_points.append({
            'title': 'Simplicity and Tax Efficiency',
            'description': 'Buy-and-hold strategy minimizes trading costs and maximizes long-term capital gains treatment. No risk of being whipsawed out of positions.',
            'evidence': f'Very low trading frequency: {result.get("num_trades", 0)} trades'
        })

    # DCA advantage (if monthly investment detected)
    if portfolio_df is not None and not portfolio_df.empty and 'Invested' in portfolio_df.columns:
        invested_growth = portfolio_df['Invested'].iloc[-1] / portfolio_df['Invested'].iloc[0]
        if invested_growth > 1.5:
            bull_points.append({
                'title': 'Dollar-Cost Averaging Benefit',
                'description': 'Monthly investments automatically buy more shares during dips and fewer during peaks, reducing average cost basis and improving long-term returns.',
                'evidence': f'Total invested grew {invested_growth:.1f}x through consistent DCA'
            })

    return bull_points


def _analyze_bear_case(strategy_key, result, trades, portfolio_df):
    """Generate bear case / pre-mortem analysis"""
    bear_points = []

    sharpe = result.get('sharpe_ratio', 0)
    max_dd = abs(result.get('max_drawdown', 0))
    num_trades = result.get('num_trades', 0)

    # Common risks
    if max_dd > 20:
        bear_points.append({
            'title': f'Severe Drawdown Risk: {max_dd:.1f}%',
            'description': f'Maximum drawdown of {max_dd:.1f}% means investors must endure significant paper losses. Many retail investors panic-sell during such drawdowns, crystallizing losses.',
            'evidence': f'Peak-to-trough decline: {max_dd:.1f}%'
        })

    if sharpe < 1.5:
        volatility_desc = "high" if sharpe < 1.0 else "moderate"
        bear_points.append({
            'title': 'Volatility Tolerance Required',
            'description': f'Sharpe ratio of {sharpe:.2f} indicates {volatility_desc} volatility relative to returns. Investors need strong conviction to hold through volatile periods.',
            'evidence': f'Sharpe: {sharpe:.2f}'
        })

    # Strategy-specific risks
    if 'tqqq' in strategy_key:
        bear_points.append({
            'title': 'Volatility Decay (Leverage Risk)',
            'description': 'TQQQ suffers from volatility decay - daily rebalancing causes losses in choppy/sideways markets. A 10% drop followed by 10% gain results in net loss due to compounding. Extended sideways markets erode value.',
            'evidence': 'Inherent to 3x leveraged ETFs'
        })

        bear_points.append({
            'title': 'Concentration Risk: Tech Sector',
            'description': 'TQQQ tracks NASDAQ-100 (tech-heavy). Strategy has zero diversification - vulnerable to tech sector crashes like 2000 dot-com bubble or 2022 tech selloff.',
            'evidence': '100% allocation to tech sector during risk-on periods'
        })

    if 'tactical' in strategy_key or 'signal' in strategy_key:
        # Check for whipsaw trades
        rapid_switches = 0
        last_trade_date = None
        for trade in trades:
            if trade.get('action') in ['BUY', 'SELL'] and trade.get('date'):
                if last_trade_date and (trade['date'] - last_trade_date).days < 30:
                    rapid_switches += 1
                last_trade_date = trade['date']

        if rapid_switches > 3:
            bear_points.append({
                'title': 'Whipsaw Risk in Ranging Markets',
                'description': f'Strategy generated {rapid_switches} rapid position switches (< 30 days apart). In choppy, range-bound markets, moving averages generate false signals, causing frequent losses.',
                'evidence': f'{rapid_switches} rapid switches detected in backtest'
            })

        bear_points.append({
            'title': 'Late Entry/Exit Problem',
            'description': 'Moving averages are lagging indicators - strategy enters after trend starts and exits after trend ends. Misses initial rally and gives back profits during reversals.',
            'evidence': 'Inherent to all MA-based systems'
        })

    if 'self_signal_fast' in strategy_key:
        bear_points.append({
            'title': 'Overtrading in Volatile Markets',
            'description': 'Fast 20/50 MA system is sensitive to noise. During 2020-style volatility spikes, rapid MA crosses lead to excessive trading, high costs, and whipsaws.',
            'evidence': 'Narrow 30-day MA buffer zone'
        })

    if 'self_signal_stable' in strategy_key:
        bear_points.append({
            'title': 'Slow Response to Crashes',
            'description': 'Stable 20/100 MA system takes time to exit. In fast crashes (e.g., COVID March 2020), strategy remains long while TQQQ plunges before 100-MA triggers sell.',
            'evidence': 'Wide 80-day MA buffer zone delays exits'
        })

    if 'buy_hold' in strategy_key:
        bear_points.append({
            'title': 'No Drawdown Protection',
            'description': 'Buy-and-hold offers zero defense during bear markets. Strategy sits through full decline of crashes. With 3x leverage, a 33% QQQ drop = 100% TQQQ loss (near-zero).',
            'evidence': 'No exit rules or stop losses'
        })

    # Parameter sensitivity
    if num_trades > 0 and num_trades < 10:
        bear_points.append({
            'title': 'Small Sample Size Risk',
            'description': f'Only {num_trades} trades in backtest. Statistical significance is low - results may not be reproducible in future periods. More data needed for confidence.',
            'evidence': f'Sample size: {num_trades} trades'
        })

    return bear_points


def _analyze_parameter_sensitivity(strategy_key, result):
    """Analyze whether strategy is curve-fitted or robust"""

    num_trades = result.get('num_trades', 0)
    sharpe = result.get('sharpe_ratio', 0)

    # Heuristic analysis
    if 'buy_hold' in strategy_key:
        return {
            'curve_fit_risk': 'Low',
            'curve_fit_explanation': 'Buy-and-hold has no parameters to optimize. Results are purely market-dependent, not curve-fitted.',
            'robustness': 'Robust',
            'robustness_explanation': 'Strategy works in any market that trends up long-term. No parameter sensitivity.'
        }

    if 'tactical' in strategy_key or 'signal' in strategy_key:
        # MA-based strategies use common parameters (20, 50, 100)
        if num_trades > 15 and sharpe > 1.0:
            return {
                'curve_fit_risk': 'Medium',
                'curve_fit_explanation': 'Moving average periods (20/50/100) are industry-standard, not data-mined. However, optimal periods may vary by market regime.',
                'robustness': 'Moderate',
                'robustness_explanation': f'Strategy performed well ({sharpe:.2f} Sharpe) with standard parameters. Should be tested across different MA periods (±10 days) to confirm robustness.'
            }
        else:
            return {
                'curve_fit_risk': 'High',
                'curve_fit_explanation': 'Low trade count or poor risk-adjusted returns suggest parameters may not be optimal or strategy doesn\'t fit this market period.',
                'robustness': 'Fragile',
                'robustness_explanation': 'Strategy may be sensitive to exact MA periods. Small parameter changes could significantly impact results. More walk-forward testing recommended.'
            }

    return {
        'curve_fit_risk': 'Medium',
        'curve_fit_explanation': 'Strategy uses fixed parameters - curve-fit risk exists but is not extreme.',
        'robustness': 'Moderate',
        'robustness_explanation': 'Limited data to assess robustness. Monte Carlo or walk-forward analysis recommended.'
    }


if __name__ == "__main__":
    main()
