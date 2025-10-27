"""
Styling and theme configurations for visualization plots.
"""

THEMES = {
    'default': {
        'style': 'seaborn-v0_8-darkgrid',
        'colors': {
            'equity': '#2E86AB',
            'drawdown': '#A23B72',
            'positive': '#06A77D',
            'negative': '#D62828',
            'buy_marker': '#06A77D',
            'sell_marker': '#D62828',
            'price': '#2E86AB',
            'indicator': '#F77F00',
        },
        'figsize': (12, 6),
        'dpi': 100,
    },
    'dark': {
        'style': 'dark_background',
        'colors': {
            'equity': '#00D9FF',
            'drawdown': '#FF6B9D',
            'positive': '#00FF88',
            'negative': '#FF3366',
            'buy_marker': '#00FF88',
            'sell_marker': '#FF3366',
            'price': '#00D9FF',
            'indicator': '#FFB800',
        },
        'figsize': (12, 6),
        'dpi': 100,
    },
    'light': {
        'style': 'seaborn-v0_8-whitegrid',
        'colors': {
            'equity': '#0077B6',
            'drawdown': '#9D4EDD',
            'positive': '#2D6A4F',
            'negative': '#C1121F',
            'buy_marker': '#2D6A4F',
            'sell_marker': '#C1121F',
            'price': '#0077B6',
            'indicator': '#F77F00',
        },
        'figsize': (12, 6),
        'dpi': 100,
    },
    'colorblind': {
        'style': 'seaborn-v0_8-whitegrid',
        'colors': {
            'equity': '#0173B2',
            'drawdown': '#DE8F05',
            'positive': '#029E73',
            'negative': '#CC78BC',
            'buy_marker': '#029E73',
            'sell_marker': '#CC78BC',
            'price': '#0173B2',
            'indicator': '#DE8F05',
        },
        'figsize': (12, 6),
        'dpi': 100,
    }
}


def get_theme(theme_name='default'):
    """
    Get theme configuration by name.
    
    Parameters
    ----------
    theme_name : str, optional
        Name of the theme. Options: 'default', 'dark', 'light', 'colorblind'.
        Default is 'default'.
    
    Returns
    -------
    dict
        Theme configuration dictionary.
    """
    return THEMES.get(theme_name, THEMES['default'])
