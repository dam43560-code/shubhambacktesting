"""
Data fetching module for retrieving historical market data
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class DataFetcher:
    """Fetches historical market data from various sources"""
    
    def __init__(self, source: str = "yahoo"):
        """
        Initialize the data fetcher
        
        Args:
            source: Data source to use (default: "yahoo")
        """
        self.source = source
        
    def fetch(
        self, 
        symbols: List[str], 
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        period: str = "1y"
    ) -> pd.DataFrame:
        """
        Fetch historical data for given symbols
        
        Args:
            symbols: List of ticker symbols
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            period: Period if dates not specified (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            
        Returns:
            DataFrame with OHLCV data
        """
        logger.info(f"Fetching data for {symbols} from {self.source}")
        
        if self.source == "yahoo":
            return self._fetch_yahoo(symbols, start_date, end_date, period)
        else:
            raise ValueError(f"Unsupported data source: {self.source}")
    
    def _fetch_yahoo(
        self, 
        symbols: List[str],
        start_date: Optional[str],
        end_date: Optional[str],
        period: str
    ) -> pd.DataFrame:
        """Fetch data from Yahoo Finance"""
        try:
            if start_date and end_date:
                if len(symbols) == 1:
                    data = yf.download(
                        symbols[0],
                        start=start_date,
                        end=end_date,
                        progress=False
                    )
                else:
                    data = yf.download(
                        symbols,
                        start=start_date,
                        end=end_date,
                        progress=False,
                        group_by='ticker'
                    )
            else:
                if len(symbols) == 1:
                    data = yf.download(
                        symbols[0],
                        period=period,
                        progress=False
                    )
                else:
                    data = yf.download(
                        symbols,
                        period=period,
                        progress=False,
                        group_by='ticker'
                    )
            
            if data.empty:
                raise ValueError("No data retrieved")
            
            # Handle single vs multiple symbols
            if len(symbols) == 1:
                # For single symbol, yfinance may return MultiIndex with ('Price', 'Ticker')
                # Flatten it to just simple column names for easier access
                if isinstance(data.columns, pd.MultiIndex):
                    # Get the price column (first level)
                    data.columns = data.columns.get_level_values(0)
                # Now create the proper MultiIndex for consistency
                data.columns = pd.MultiIndex.from_product([symbols, list(data.columns)])
            
            logger.info(f"Successfully fetched {len(data)} rows of data")
            return data
            
        except Exception as e:
            logger.error(f"Error fetching data: {e}")
            raise
    
    def get_default_symbols(self) -> List[str]:
        """Get default symbols for testing"""
        return ["AAPL", "MSFT", "GOOGL"]
