import unittest
import tempfile
import shutil
from pathlib import Path

from backtester.data import DataManager


class TestIntegration(unittest.TestCase):
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.dm = DataManager(cache_dir=self.temp_dir)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    @unittest.skipIf(True, "Integration test - requires network connection")
    def test_fetch_real_gold_data(self):
        df = self.dm.get_data(
            ticker="GC=F",
            interval="1d",
            period="1mo"
        )
        
        self.assertFalse(df.empty)
        self.assertIn('Open', df.columns)
        self.assertIn('High', df.columns)
        self.assertIn('Low', df.columns)
        self.assertIn('Close', df.columns)
        self.assertIn('Volume', df.columns)
        
        self.assertTrue(df.index.is_monotonic_increasing)
        
        cache_files = list(Path(self.temp_dir).glob("*.parquet"))
        self.assertEqual(len(cache_files), 1)
        
        df2 = self.dm.get_data(
            ticker="GC=F",
            interval="1d",
            period="1mo"
        )
        
        self.assertEqual(len(df), len(df2))
    
    @unittest.skipIf(True, "Integration test - requires network connection")
    def test_multiple_intervals(self):
        df_daily = self.dm.get_data("GC=F", interval="1d", period="1mo")
        df_hourly = self.dm.get_data("GC=F", interval="1h", lookback_days=7)
        
        self.assertFalse(df_daily.empty)
        self.assertFalse(df_hourly.empty)
        
        self.assertGreater(len(df_hourly), len(df_daily))
        
        cache_files = list(Path(self.temp_dir).glob("*.parquet"))
        self.assertEqual(len(cache_files), 2)


if __name__ == '__main__':
    unittest.main()
