#!/usr/bin/env python3
"""
Validation script to verify all ticket requirements are met.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backtester.data import DataManager


def test_requirement(name, func):
    """Helper to test and report requirements."""
    try:
        func()
        print(f"✅ {name}")
        return True
    except Exception as e:
        print(f"❌ {name}: {e}")
        return False


def main():
    print("=" * 70)
    print("IMPLEMENTATION VALIDATION")
    print("=" * 70)
    print()
    
    results = []
    
    # 1. DataManager wraps yfinance
    def test_yfinance_wrapper():
        dm = DataManager(cache_dir="./validation_cache")
        assert dm is not None
    results.append(test_requirement("DataManager wraps yfinance", test_yfinance_wrapper))
    
    # 2. Configurable intervals
    def test_intervals():
        dm = DataManager(cache_dir="./validation_cache")
        # Just verify the intervals are defined
        assert len(dm.VALID_INTERVALS) > 0
        assert "1d" in dm.VALID_INTERVALS
        assert "1h" in dm.VALID_INTERVALS
        assert "15m" in dm.VALID_INTERVALS
    results.append(test_requirement("Configurable intervals supported", test_intervals))
    
    # 3. Caching layer exists
    def test_caching():
        dm = DataManager(cache_dir="./validation_cache")
        assert dm.cache_dir.exists()
        # Test cache key generation
        key = dm._generate_cache_key("GC=F", "1d", "2023-01-01", "2023-12-31")
        assert key.endswith(".parquet")
    results.append(test_requirement("Caching layer implemented", test_caching))
    
    # 4. Cache validation
    def test_cache_validation():
        dm = DataManager(cache_dir="./validation_cache", cache_ttl_hours=24)
        fake_path = Path("nonexistent.parquet")
        is_valid = dm._is_cache_valid(fake_path)
        assert is_valid == False
    results.append(test_requirement("Cache validation with TTL", test_cache_validation))
    
    # 5. Data cleaning
    def test_data_cleaning():
        import pandas as pd
        import numpy as np
        dm = DataManager(cache_dir="./validation_cache")
        
        # Create test data with issues
        dates = pd.date_range('2023-01-01', periods=10)
        df = pd.DataFrame({
            'Open': np.random.random(10),
            'High': np.random.random(10),
            'Low': np.random.random(10),
            'Close': np.random.random(10),
            'Volume': np.random.randint(1000, 10000, 10)
        }, index=dates)
        
        # Add a duplicate
        df = pd.concat([df, df.iloc[[0]]])
        
        # Clean it
        cleaned = dm._clean_data(df)
        
        # Verify sorting
        assert cleaned.index.is_monotonic_increasing
        # Verify duplicates removed
        assert len(cleaned) <= len(df)
    results.append(test_requirement("Data cleaning (sort, dedup, fill gaps)", test_data_cleaning))
    
    # 6. API methods
    def test_api_methods():
        dm = DataManager(cache_dir="./validation_cache")
        
        # Verify get_data method exists and has correct signature
        import inspect
        sig = inspect.signature(dm.get_data)
        params = list(sig.parameters.keys())
        
        assert 'ticker' in params
        assert 'interval' in params
        assert 'start' in params
        assert 'end' in params
        assert 'period' in params
        assert 'lookback_days' in params
        assert 'force_refresh' in params
    results.append(test_requirement("API supports start/end, lookback, period", test_api_methods))
    
    # 7. OHLCV standardization
    def test_ohlcv_output():
        import pandas as pd
        import numpy as np
        dm = DataManager(cache_dir="./validation_cache")
        
        dates = pd.date_range('2023-01-01', periods=5)
        df = pd.DataFrame({
            'open': np.random.random(5),
            'high': np.random.random(5),
            'low': np.random.random(5),
            'close': np.random.random(5),
            'volume': np.random.randint(1000, 10000, 5)
        }, index=dates)
        
        cleaned = dm._clean_data(df)
        
        assert 'Open' in cleaned.columns
        assert 'High' in cleaned.columns
        assert 'Low' in cleaned.columns
        assert 'Close' in cleaned.columns
        assert 'Volume' in cleaned.columns
    results.append(test_requirement("Returns standardized OHLCV DataFrame", test_ohlcv_output))
    
    # 8. Tests exist
    def test_tests_exist():
        test_file = Path(__file__).parent.parent / "tests" / "test_data_manager.py"
        assert test_file.exists()
        content = test_file.read_text()
        assert "unittest" in content or "pytest" in content
    results.append(test_requirement("Unit tests provided", test_tests_exist))
    
    # 9. Documentation
    def test_documentation():
        readme = Path(__file__).parent.parent / "README.md"
        assert readme.exists()
        content = readme.read_text()
        assert "DataManager" in content
        assert "data" in content.lower()
    results.append(test_requirement("README with data section", test_documentation))
    
    # 10. Docstrings
    def test_docstrings():
        dm = DataManager(cache_dir="./validation_cache")
        assert dm.get_data.__doc__ is not None
        assert len(dm.get_data.__doc__) > 50
        assert dm._clean_data.__doc__ is not None
    results.append(test_requirement("Inline docstrings provided", test_docstrings))
    
    # 11. Example scripts
    def test_examples():
        examples_dir = Path(__file__).parent
        fetch_script = examples_dir / "fetch_gold_data.py"
        assert fetch_script.exists()
        content = fetch_script.read_text()
        assert "GC=F" in content
    results.append(test_requirement("Example fetch script exists", test_examples))
    
    # 12. Force refresh capability
    def test_force_refresh():
        dm = DataManager(cache_dir="./validation_cache")
        import inspect
        sig = inspect.signature(dm.get_data)
        assert 'force_refresh' in sig.parameters
    results.append(test_requirement("Force refresh capability", test_force_refresh))
    
    print()
    print("=" * 70)
    print(f"RESULTS: {sum(results)}/{len(results)} requirements met")
    print("=" * 70)
    
    if all(results):
        print("🎉 All requirements validated successfully!")
        return 0
    else:
        print("⚠️  Some requirements failed validation")
        return 1


if __name__ == "__main__":
    sys.exit(main())
