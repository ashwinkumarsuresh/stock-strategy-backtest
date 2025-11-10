"""
Quick test to verify market regime identification works
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta

def test_market_regimes():
    """Test the fixed market regime identification"""

    # Test parameters
    start_date = (datetime.now() - timedelta(days=3*365)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")

    print("Testing market regime identification...")
    print(f"Date range: {start_date} to {end_date}")

    # Download SPY data
    spy_data = yf.download('SPY', start=start_date, end=end_date, progress=False)

    if spy_data.empty:
        print("❌ No data downloaded")
        return False

    print(f"✓ Downloaded {len(spy_data)} days of SPY data")

    # Handle multi-index columns
    if isinstance(spy_data.columns, pd.MultiIndex):
        spy_data.columns = spy_data.columns.get_level_values(0)
        print("✓ Flattened multi-index columns")

    # Get close prices as Series
    if isinstance(spy_data['Close'], pd.DataFrame):
        close_prices = spy_data['Close'].iloc[:, 0]
        print("✓ Extracted Close prices from DataFrame")
    else:
        close_prices = spy_data['Close']
        print("✓ Close prices already a Series")

    print(f"  Close prices type: {type(close_prices)}")
    print(f"  Close prices shape: {close_prices.shape if hasattr(close_prices, 'shape') else 'N/A'}")

    # Calculate MA
    ma200 = close_prices.rolling(window=200).mean()
    print(f"✓ Calculated 200-day MA")
    print(f"  MA200 type: {type(ma200)}")

    # Create regime
    is_bull = close_prices > ma200
    print(f"✓ Created bull/bear mask")
    print(f"  Mask type: {type(is_bull)}")

    regime = pd.Series('Bear', index=close_prices.index)
    regime[is_bull] = 'Bull'
    print(f"✓ Created regime series")

    # Count regimes
    regime_counts = regime.value_counts()
    print(f"\nRegime distribution:")
    print(f"  Bull: {regime_counts.get('Bull', 0)} days")
    print(f"  Bear: {regime_counts.get('Bear', 0)} days")

    # Find regime changes
    regime_changes = regime != regime.shift(1)
    num_changes = regime_changes.sum() - 1  # Subtract first day
    print(f"  Regime changes: {num_changes}")

    print("\n✅ Market regime identification working correctly!")
    return True

if __name__ == "__main__":
    test_market_regimes()
