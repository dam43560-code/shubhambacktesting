import os
import hashlib
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Union

import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)


class DataManager:
    """
    A data manager that wraps yfinance to fetch market data with caching capabilities.
    
    Features:
    - Fetches data from yfinance for configurable intervals (1d, 1h, 15m, etc.)
    - Caches data as parquet files keyed by ticker, interval, and date range
    - Validates and refreshes stale data based on configurable TTL
    - Cleans data: sorts index, fills small gaps, alerts on large gaps, drops duplicates
    - Provides flexible API for requesting historical data
    
    Example:
        >>> dm = DataManager(cache_dir="./data_cache")
        >>> df = dm.get_data("GC=F", start="2023-01-01", end="2023-12-31", interval="1d")
        >>> # Subsequent calls with same parameters will use cached data
        >>> df2 = dm.get_data("GC=F", start="2023-01-01", end="2023-12-31", interval="1d")
    """
    
    VALID_INTERVALS = ['1m', '2m', '5m', '15m', '30m', '60m', '90m', '1h', '1d', '5d', '1wk', '1mo', '3mo']
    
    def __init__(
        self,
        cache_dir: str = "./data_cache",
        cache_ttl_hours: int = 24,
        max_gap_fill_size: int = 3,
        max_missing_threshold: float = 0.05
    ):
        """
        Initialize the DataManager.
        
        Args:
            cache_dir: Directory to store cached data files
            cache_ttl_hours: Time-to-live for cached data in hours (default: 24)
            max_gap_fill_size: Maximum number of consecutive NaN values to fill (default: 3)
            max_missing_threshold: Threshold for alerting on missing data (default: 0.05 = 5%)
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_ttl_hours = cache_ttl_hours
        self.max_gap_fill_size = max_gap_fill_size
        self.max_missing_threshold = max_missing_threshold
        
        logging.basicConfig(level=logging.INFO)
    
    def _generate_cache_key(
        self,
        ticker: str,
        interval: str,
        start: str,
        end: str
    ) -> str:
        """
        Generate a unique cache key based on fetch parameters.
        
        Args:
            ticker: Ticker symbol
            interval: Data interval
            start: Start date
            end: End date
            
        Returns:
            Cache key string
        """
        key_string = f"{ticker}_{interval}_{start}_{end}"
        hash_suffix = hashlib.md5(key_string.encode()).hexdigest()[:8]
        return f"{ticker}_{interval}_{hash_suffix}.parquet"
    
    def _is_cache_valid(self, cache_path: Path) -> bool:
        """
        Check if cached file exists and is not stale.
        
        Args:
            cache_path: Path to cache file
            
        Returns:
            True if cache is valid, False otherwise
        """
        if not cache_path.exists():
            return False
        
        file_age = datetime.now() - datetime.fromtimestamp(cache_path.stat().st_mtime)
        is_valid = file_age < timedelta(hours=self.cache_ttl_hours)
        
        if not is_valid:
            logger.info(f"Cache expired: {cache_path.name} (age: {file_age})")
        
        return is_valid
    
    def _fetch_from_yfinance(
        self,
        ticker: str,
        interval: str,
        start: Optional[str] = None,
        end: Optional[str] = None,
        period: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Fetch data from yfinance.
        
        Args:
            ticker: Ticker symbol (e.g., "GC=F" for gold futures)
            interval: Data interval (e.g., "1d", "1h", "15m")
            start: Start date in YYYY-MM-DD format
            end: End date in YYYY-MM-DD format
            period: Alternative to start/end (e.g., "1mo", "1y", "max")
            
        Returns:
            DataFrame with OHLCV data
            
        Raises:
            ValueError: If invalid interval or no data returned
        """
        if interval not in self.VALID_INTERVALS:
            raise ValueError(
                f"Invalid interval '{interval}'. Must be one of {self.VALID_INTERVALS}"
            )
        
        logger.info(f"Fetching {ticker} data from yfinance (interval={interval})")
        
        ticker_obj = yf.Ticker(ticker)
        
        if period:
            df = ticker_obj.history(period=period, interval=interval)
        else:
            df = ticker_obj.history(start=start, end=end, interval=interval)
        
        if df.empty:
            raise ValueError(
                f"No data returned from yfinance for {ticker} "
                f"(interval={interval}, start={start}, end={end}, period={period})"
            )
        
        return df
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the fetched data.
        
        Steps:
        1. Remove duplicates
        2. Sort by datetime index
        3. Forward/backfill small gaps
        4. Alert on large missing sections
        5. Standardize column names
        
        Args:
            df: Raw DataFrame from yfinance
            
        Returns:
            Cleaned DataFrame
        """
        logger.info(f"Cleaning data: {len(df)} rows before cleaning")
        
        original_length = len(df)
        
        df = df.copy()
        
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        
        df = df.sort_index()
        
        df = df[~df.index.duplicated(keep='first')]
        
        duplicates_removed = original_length - len(df)
        if duplicates_removed > 0:
            logger.info(f"Removed {duplicates_removed} duplicate rows")
        
        for column in df.columns:
            if df[column].dtype in ['float64', 'int64']:
                missing_mask = df[column].isna()
                
                if missing_mask.sum() > 0:
                    total_missing = missing_mask.sum()
                    missing_pct = total_missing / len(df)
                    
                    if missing_pct > self.max_missing_threshold:
                        logger.warning(
                            f"Column '{column}' has {total_missing} missing values "
                            f"({missing_pct:.2%}) - exceeds threshold of "
                            f"{self.max_missing_threshold:.2%}"
                        )
                    
                    missing_groups = missing_mask.ne(missing_mask.shift()).cumsum()
                    gap_sizes = missing_mask.groupby(missing_groups).sum()
                    small_gaps = gap_sizes[gap_sizes <= self.max_gap_fill_size]
                    
                    if len(small_gaps) > 0:
                        df[column] = df[column].ffill(limit=self.max_gap_fill_size)
                        df[column] = df[column].bfill(limit=self.max_gap_fill_size)
                        filled_count = total_missing - df[column].isna().sum()
                        logger.info(
                            f"Filled {filled_count} small gaps in column '{column}'"
                        )
        
        standard_columns = {
            'Open': 'Open',
            'High': 'High',
            'Low': 'Low',
            'Close': 'Close',
            'Volume': 'Volume'
        }
        
        df.columns = df.columns.str.capitalize()
        df = df.rename(columns=standard_columns)
        
        logger.info(f"Data cleaned: {len(df)} rows after cleaning")
        
        return df
    
    def get_data(
        self,
        ticker: str,
        interval: str = "1d",
        start: Optional[str] = None,
        end: Optional[str] = None,
        period: Optional[str] = None,
        lookback_days: Optional[int] = None,
        force_refresh: bool = False
    ) -> pd.DataFrame:
        """
        Get market data with caching.
        
        This is the main API method for fetching data. It will:
        1. Check if valid cached data exists (unless force_refresh=True)
        2. Return cached data if valid
        3. Otherwise, fetch from yfinance, clean, and cache
        
        Args:
            ticker: Ticker symbol (e.g., "GC=F" for gold futures)
            interval: Data interval (default: "1d")
                Valid values: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo
            start: Start date in YYYY-MM-DD format
            end: End date in YYYY-MM-DD format
            period: Alternative to start/end (e.g., "1mo", "1y", "max")
            lookback_days: Alternative to start - fetches data from N days ago to now
            force_refresh: If True, ignore cache and fetch fresh data
            
        Returns:
            DataFrame with standardized OHLCV columns and datetime index
            
        Examples:
            >>> dm = DataManager()
            >>> # Fetch with explicit date range
            >>> df = dm.get_data("GC=F", start="2023-01-01", end="2023-12-31")
            >>> 
            >>> # Fetch with lookback window
            >>> df = dm.get_data("GC=F", lookback_days=30)
            >>> 
            >>> # Fetch with period
            >>> df = dm.get_data("GC=F", period="1y")
            >>> 
            >>> # Fetch hourly data
            >>> df = dm.get_data("GC=F", interval="1h", period="1mo")
            >>> 
            >>> # Force refresh cache
            >>> df = dm.get_data("GC=F", period="1y", force_refresh=True)
        """
        if lookback_days is not None:
            end = datetime.now().strftime("%Y-%m-%d")
            start = (datetime.now() - timedelta(days=lookback_days)).strftime("%Y-%m-%d")
        elif period:
            start = period
            end = period
        elif not start or not end:
            raise ValueError(
                "Must provide either: (start AND end), period, or lookback_days"
            )
        
        cache_key = self._generate_cache_key(ticker, interval, str(start), str(end))
        cache_path = self.cache_dir / cache_key
        
        if not force_refresh and self._is_cache_valid(cache_path):
            logger.info(f"Loading data from cache: {cache_key}")
            df = pd.read_parquet(cache_path)
            return df
        
        if period:
            df = self._fetch_from_yfinance(ticker, interval, period=period)
        else:
            df = self._fetch_from_yfinance(ticker, interval, start=start, end=end)
        
        df = self._clean_data(df)
        
        logger.info(f"Caching data to: {cache_key}")
        df.to_parquet(cache_path)
        
        return df
    
    def clear_cache(self, ticker: Optional[str] = None):
        """
        Clear cached data files.
        
        Args:
            ticker: If provided, only clear cache for this ticker.
                   If None, clear all cache files.
        """
        pattern = f"{ticker}_*.parquet" if ticker else "*.parquet"
        
        for cache_file in self.cache_dir.glob(pattern):
            cache_file.unlink()
            logger.info(f"Deleted cache file: {cache_file.name}")
        
        logger.info("Cache cleared")
    
    def get_cache_info(self) -> pd.DataFrame:
        """
        Get information about cached files.
        
        Returns:
            DataFrame with cache file information (name, size, modified time, age)
        """
        cache_files = list(self.cache_dir.glob("*.parquet"))
        
        if not cache_files:
            return pd.DataFrame(columns=['file', 'size_mb', 'modified', 'age_hours'])
        
        info = []
        for cache_file in cache_files:
            stat = cache_file.stat()
            modified = datetime.fromtimestamp(stat.st_mtime)
            age = (datetime.now() - modified).total_seconds() / 3600
            
            info.append({
                'file': cache_file.name,
                'size_mb': stat.st_size / (1024 * 1024),
                'modified': modified,
                'age_hours': age
            })
        
        return pd.DataFrame(info).sort_values('modified', ascending=False)
