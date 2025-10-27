import os
import tempfile
import shutil
from datetime import datetime, timedelta
from pathlib import Path
import unittest
from unittest.mock import patch, MagicMock

import pandas as pd
import numpy as np

from backtester.data import DataManager


class TestDataManager(unittest.TestCase):
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.dm = DataManager(
            cache_dir=self.temp_dir,
            cache_ttl_hours=24,
            max_gap_fill_size=3,
            max_missing_threshold=0.05
        )
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def _create_mock_dataframe(self, days=30, has_duplicates=False, has_gaps=False):
        dates = pd.date_range(start='2023-01-01', periods=days, freq='D')
        
        df = pd.DataFrame({
            'Open': np.random.uniform(1800, 2000, days),
            'High': np.random.uniform(2000, 2100, days),
            'Low': np.random.uniform(1700, 1800, days),
            'Close': np.random.uniform(1800, 2000, days),
            'Volume': np.random.randint(10000, 100000, days)
        }, index=dates)
        
        if has_duplicates:
            df = pd.concat([df, df.iloc[[5, 10]]])
        
        if has_gaps:
            df.iloc[5:8, df.columns.get_loc('Close')] = np.nan
        
        return df
    
    def test_initialization(self):
        self.assertTrue(Path(self.temp_dir).exists())
        self.assertEqual(self.dm.cache_ttl_hours, 24)
        self.assertEqual(self.dm.max_gap_fill_size, 3)
    
    def test_generate_cache_key(self):
        key1 = self.dm._generate_cache_key("GC=F", "1d", "2023-01-01", "2023-12-31")
        key2 = self.dm._generate_cache_key("GC=F", "1d", "2023-01-01", "2023-12-31")
        key3 = self.dm._generate_cache_key("GC=F", "1h", "2023-01-01", "2023-12-31")
        
        self.assertEqual(key1, key2)
        self.assertNotEqual(key1, key3)
        self.assertTrue(key1.endswith('.parquet'))
        self.assertTrue(key1.startswith('GC=F'))
    
    def test_is_cache_valid_nonexistent(self):
        cache_path = Path(self.temp_dir) / "nonexistent.parquet"
        self.assertFalse(self.dm._is_cache_valid(cache_path))
    
    def test_is_cache_valid_fresh(self):
        cache_path = Path(self.temp_dir) / "test.parquet"
        df = self._create_mock_dataframe()
        df.to_parquet(cache_path)
        
        self.assertTrue(self.dm._is_cache_valid(cache_path))
    
    def test_is_cache_valid_stale(self):
        cache_path = Path(self.temp_dir) / "test.parquet"
        df = self._create_mock_dataframe()
        df.to_parquet(cache_path)
        
        two_days_ago = (datetime.now() - timedelta(days=2)).timestamp()
        os.utime(cache_path, (two_days_ago, two_days_ago))
        
        self.assertFalse(self.dm._is_cache_valid(cache_path))
    
    def test_clean_data_removes_duplicates(self):
        df = self._create_mock_dataframe(days=30, has_duplicates=True)
        initial_len = len(df)
        
        cleaned = self.dm._clean_data(df)
        
        self.assertLess(len(cleaned), initial_len)
        self.assertEqual(len(cleaned.index), len(cleaned.index.unique()))
    
    def test_clean_data_sorts_index(self):
        df = self._create_mock_dataframe(days=30)
        df = df.sort_index(ascending=False)
        
        cleaned = self.dm._clean_data(df)
        
        self.assertTrue(cleaned.index.is_monotonic_increasing)
    
    def test_clean_data_fills_small_gaps(self):
        df = self._create_mock_dataframe(days=30, has_gaps=True)
        
        df.iloc[5, df.columns.get_loc('Close')] = np.nan
        df.iloc[6, df.columns.get_loc('Close')] = np.nan
        
        cleaned = self.dm._clean_data(df)
        
        gaps_filled = df['Close'].isna().sum() > cleaned['Close'].isna().sum()
        self.assertTrue(gaps_filled or cleaned['Close'].isna().sum() == 0)
    
    def test_clean_data_standardizes_columns(self):
        df = self._create_mock_dataframe(days=30)
        
        cleaned = self.dm._clean_data(df)
        
        expected_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        for col in expected_columns:
            self.assertIn(col, cleaned.columns)
    
    @patch('backtester.data.data_manager.yf.Ticker')
    def test_fetch_from_yfinance(self, mock_ticker):
        mock_data = self._create_mock_dataframe(days=30)
        mock_ticker.return_value.history.return_value = mock_data
        
        df = self.dm._fetch_from_yfinance(
            "GC=F",
            "1d",
            start="2023-01-01",
            end="2023-01-31"
        )
        
        self.assertFalse(df.empty)
        self.assertEqual(len(df), 30)
        mock_ticker.assert_called_once_with("GC=F")
    
    @patch('backtester.data.data_manager.yf.Ticker')
    def test_fetch_from_yfinance_empty_response(self, mock_ticker):
        mock_ticker.return_value.history.return_value = pd.DataFrame()
        
        with self.assertRaises(ValueError) as context:
            self.dm._fetch_from_yfinance(
                "INVALID",
                "1d",
                start="2023-01-01",
                end="2023-01-31"
            )
        
        self.assertIn("No data returned", str(context.exception))
    
    def test_fetch_from_yfinance_invalid_interval(self):
        with self.assertRaises(ValueError) as context:
            self.dm._fetch_from_yfinance(
                "GC=F",
                "invalid",
                start="2023-01-01",
                end="2023-01-31"
            )
        
        self.assertIn("Invalid interval", str(context.exception))
    
    @patch('backtester.data.data_manager.yf.Ticker')
    def test_get_data_with_cache(self, mock_ticker):
        mock_data = self._create_mock_dataframe(days=30)
        mock_ticker.return_value.history.return_value = mock_data
        
        df1 = self.dm.get_data(
            "GC=F",
            start="2023-01-01",
            end="2023-01-31"
        )
        
        df2 = self.dm.get_data(
            "GC=F",
            start="2023-01-01",
            end="2023-01-31"
        )
        
        self.assertEqual(len(df1), len(df2))
        mock_ticker.assert_called_once()
    
    @patch('backtester.data.data_manager.yf.Ticker')
    def test_get_data_force_refresh(self, mock_ticker):
        mock_data = self._create_mock_dataframe(days=30)
        mock_ticker.return_value.history.return_value = mock_data
        
        df1 = self.dm.get_data(
            "GC=F",
            start="2023-01-01",
            end="2023-01-31"
        )
        
        df2 = self.dm.get_data(
            "GC=F",
            start="2023-01-01",
            end="2023-01-31",
            force_refresh=True
        )
        
        self.assertEqual(mock_ticker.call_count, 2)
    
    @patch('backtester.data.data_manager.yf.Ticker')
    def test_get_data_with_lookback(self, mock_ticker):
        mock_data = self._create_mock_dataframe(days=30)
        mock_ticker.return_value.history.return_value = mock_data
        
        df = self.dm.get_data("GC=F", lookback_days=30)
        
        self.assertFalse(df.empty)
        mock_ticker.assert_called_once()
    
    @patch('backtester.data.data_manager.yf.Ticker')
    def test_get_data_with_period(self, mock_ticker):
        mock_data = self._create_mock_dataframe(days=30)
        mock_ticker.return_value.history.return_value = mock_data
        
        df = self.dm.get_data("GC=F", period="1mo")
        
        self.assertFalse(df.empty)
        mock_ticker.return_value.history.assert_called_with(period="1mo", interval="1d")
    
    def test_get_data_missing_parameters(self):
        with self.assertRaises(ValueError) as context:
            self.dm.get_data("GC=F")
        
        self.assertIn("Must provide either", str(context.exception))
    
    @patch('backtester.data.data_manager.yf.Ticker')
    def test_clear_cache(self, mock_ticker):
        mock_data = self._create_mock_dataframe(days=30)
        mock_ticker.return_value.history.return_value = mock_data
        
        self.dm.get_data("GC=F", start="2023-01-01", end="2023-01-31")
        self.dm.get_data("CL=F", start="2023-01-01", end="2023-01-31")
        
        cache_files_before = list(Path(self.temp_dir).glob("*.parquet"))
        self.assertEqual(len(cache_files_before), 2)
        
        self.dm.clear_cache()
        
        cache_files_after = list(Path(self.temp_dir).glob("*.parquet"))
        self.assertEqual(len(cache_files_after), 0)
    
    @patch('backtester.data.data_manager.yf.Ticker')
    def test_clear_cache_specific_ticker(self, mock_ticker):
        mock_data = self._create_mock_dataframe(days=30)
        mock_ticker.return_value.history.return_value = mock_data
        
        self.dm.get_data("GC=F", start="2023-01-01", end="2023-01-31")
        self.dm.get_data("CL=F", start="2023-01-01", end="2023-01-31")
        
        self.dm.clear_cache(ticker="GC=F")
        
        cache_files = list(Path(self.temp_dir).glob("*.parquet"))
        self.assertEqual(len(cache_files), 1)
        self.assertTrue(cache_files[0].name.startswith("CL=F"))
    
    @patch('backtester.data.data_manager.yf.Ticker')
    def test_get_cache_info(self, mock_ticker):
        mock_data = self._create_mock_dataframe(days=30)
        mock_ticker.return_value.history.return_value = mock_data
        
        self.dm.get_data("GC=F", start="2023-01-01", end="2023-01-31")
        
        info = self.dm.get_cache_info()
        
        self.assertEqual(len(info), 1)
        self.assertIn('file', info.columns)
        self.assertIn('size_mb', info.columns)
        self.assertIn('modified', info.columns)
        self.assertIn('age_hours', info.columns)
    
    def test_get_cache_info_empty(self):
        info = self.dm.get_cache_info()
        
        self.assertEqual(len(info), 0)


if __name__ == '__main__':
    unittest.main()
