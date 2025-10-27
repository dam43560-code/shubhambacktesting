# Changelog

All notable changes to the Visualization Module will be documented in this file.

## [1.0.0] - 2024-10-27

### Added
- Initial release of visualization module
- `plot_equity_curve()` - Portfolio equity curve visualization with benchmark comparison
- `plot_drawdown()` - Drawdown analysis with automatic max drawdown annotation
- `plot_monthly_returns_heatmap()` - Calendar-style monthly returns heatmap
- `plot_strategy_comparison()` - Multi-strategy performance comparison
- `plot_price_with_trades()` - Price charts with trade entry/exit markers and indicators
- `create_dashboard()` - Comprehensive multi-chart dashboard
- Four color themes: default, dark, light, and colorblind-friendly
- Support for multiple data formats: pandas Series/DataFrame, numpy arrays, Python lists
- Graceful handling of empty data and varying data lengths
- High-resolution export capabilities (PNG, PDF, SVG, JPG)
- Comprehensive documentation and usage guide
- Demo script showcasing all features
- Quick start example for rapid prototyping
- Unit tests for core functionality
- Setup.py for package installation

### Features
- Automatic date formatting for time series
- Customizable figure sizes and DPI settings
- Warning system for data inconsistencies
- Memory-efficient plotting for large datasets
- Returns matplotlib Figure objects for further customization
- Optional automatic file saving
- Legend and grid support
- Professional styling with seaborn integration

### Documentation
- README.md with comprehensive overview
- USAGE_GUIDE.md with detailed examples and best practices
- Inline docstrings for all functions
- Type hints for better IDE support
- Example scripts demonstrating all features

### Dependencies
- matplotlib >= 3.5.0
- seaborn >= 0.12.0
- numpy >= 1.21.0
- pandas >= 1.3.0

### Notes
- Uses 'ME' instead of deprecated 'M' for month-end frequency
- Tested with Python 3.7+
- Compatible with Jupyter notebooks
- All functions accept optional theme parameter
