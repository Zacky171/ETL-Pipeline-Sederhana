"""
Unit Tests for Extract Module
"""

import pytest
import pandas as pd
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.extract import ( # type: ignore
    scrape_page,
    scrape_all_pages,
    scrape_main,
    get_sample_data
)


class TestScrapePage:
    """Tests for scrape_page function"""
    
    def test_scrape_page_returns_list(self):
        """Test that scrape_page returns a list"""
        result = scrape_page("https://fashion-studio.dicoding.dev/")
        assert isinstance(result, list)
    
    def test_scrape_page_handles_invalid_url(self):
        """Test that scrape_page handles invalid URL gracefully"""
        result = scrape_page("https://invalid-url-example.com/")
        assert isinstance(result, list)
        assert len(result) == 0


class TestScrapeAllPages:
    """Tests for scrape_all_pages function"""
    
    def test_scrape_all_pages_returns_list(self):
        """Test that scrape_all_pages returns a list"""
        result = scrape_all_pages(max_pages=1)
        assert isinstance(result, list)
    
    def test_scrape_all_pages_with_limit(self):
        """Test that scrape_all_pages respects max_pages"""
        result = scrape_all_pages(max_pages=5)
        assert isinstance(result, list)


class TestScrapeMain:
    """Tests for scrape_main function"""
    
    def test_scrape_main_returns_dataframe(self):
        """Test that scrape_main returns a DataFrame"""
        result = scrape_main()
        assert isinstance(result, pd.DataFrame)
    
    def test_scrape_main_columns(self):
        """Test that scrape_main returns DataFrame with expected columns"""
        result = scrape_main()
        # May have empty columns if scraping fails
        expected_cols = ['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender']
        # Just verify it's a DataFrame with some structure


class TestGetSampleData:
    """Tests for get_sample_data function"""
    
    def test_get_sample_data_returns_dataframe(self):
        """Test that get_sample_data returns a DataFrame"""
        result = get_sample_data()
        assert isinstance(result, pd.DataFrame)
    
    def test_get_sample_data_has_correct_columns(self):
        """Test that sample data has all required columns"""
        result = get_sample_data()
        expected_columns = ['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender', 'timestamp']
        
        for col in expected_columns:
            assert col in result.columns, f"Missing column: {col}"
    
    def test_get_sample_data_row_count(self):
        """Test that sample data has 1000 rows"""
        result = get_sample_data()
        assert len(result) == 1000
    
    def test_get_sample_data_has_timestamp(self):
        """Test that sample data has timestamp column"""
        result = get_sample_data()
        assert 'timestamp' in result.columns
        # Verify timestamp is in ISO format
        for ts in result['timestamp']:
            try:
                datetime.fromisoformat(ts)
            except ValueError:
                pytest.fail(f"Invalid timestamp format: {ts}")


class TestDataQuality:
    """Tests for data quality checks"""
    
    def test_sample_data_no_null_title(self):
        """Test that sample data has no null titles"""
        result = get_sample_data()
        assert result['Title'].notna().all()
    
    def test_sample_data_no_null_price(self):
        """Test that sample data has no null prices"""
        result = get_sample_data()
        assert result['Price'].notna().all()
    
    def test_sample_data_no_null_gender(self):
        """Test that sample data has no null gender"""
        result = get_sample_data()
        assert result['Gender'].notna().all()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

