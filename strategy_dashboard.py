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

# Add strategies folder to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'strategies'))

# Page configuration
st.set_page_config(
    page_title="Strategy Performance Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
                st.session_state.results[strategy_key] = run_strategy(
                    strategy_key,
                    start_date.strftime("%Y-%m-%d"),
                    end_date.strftime("%Y-%m-%d"),
                    initial_cash,
                    monthly_investment
                )
                progress_bar.progress((idx + 1) / len(selected_strategies))

            progress_bar.empty()
            st.success("✅ Backtests completed!")

    # Display Results
    if st.session_state.results:
        # Tabs for different views
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "📈 Overview",
            "💰 Performance Metrics",
            "📊 Comparative Analysis",
            "📋 Trades",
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
            display_custom_investment_comparison(selected_strategies, available_strategies, start_date, end_date)

        with tab6:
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
        if result:
            with cols[idx]:
                st.subheader(strategy_names[strategy_key])

                roi = result['roi']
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


if __name__ == "__main__":
    main()
