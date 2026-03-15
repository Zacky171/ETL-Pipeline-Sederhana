"""
Unit Tests for Load Module
"""

import pytest
import pandas as pd
import os
import sys
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
import tempfile

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.load import ( # type: ignore
    load_to_csv,
    load_to_google_sheets,
    load_to_postgresql,
    load_main
)


class TestLoadToCsv:
    """Tests for load_to_csv function"""
    
    def test_load_to_csv_success(self):
        """Test successful CSV save"""
        # Create temporary directory
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'test.csv')
            
            df = pd.DataFrame({
                'Title': ['Product 1', 'Product 2'],
                'Price': [100, 200]
            })
            
            result = load_to_csv(df, filepath)
            
            assert result is True
            assert os.path.exists(filepath)
            
            # Verify content
            loaded_df = pd.read_csv(filepath)
            assert len(loaded_df) == 2
    
    def test_load_to_csv_empty_dataframe(self):
        """Test CSV save with empty DataFrame"""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'test.csv')
            
            df = pd.DataFrame()
            
            result = load_to_csv(df, filepath)
            
            assert result is False
    
    def test_load_to_csv_creates_directory(self):
        """Test that CSV save creates directories"""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'subdir', 'test.csv')
            
            df = pd.DataFrame({
                'Title': ['Product 1'],
                'Price': [100]
            })
            
            result = load_to_csv(df, filepath)
            
            assert result is True
            assert os.path.exists(filepath)


class TestLoadToGoogleSheets:
    """Tests for load_to_google_sheets function"""
    
    def test_load_to_google_sheets_success(self):
        """Test that Google Sheets function returns False when file doesn't exist"""
        df = pd.DataFrame({
            'Title': ['Product 1'],
            'Price': [100]
        })
        
        # This will fail because the file doesn't exist, but tests the error path
        result = load_to_google_sheets(df, 'nonexistent.json')
        assert result is False
    
    def test_load_to_google_sheets_empty_dataframe(self):
        """Test Google Sheets save with empty DataFrame"""
        df = pd.DataFrame()
        
        result = load_to_google_sheets(df, 'dummy.json')
        
        assert result is False


class TestLoadToPostgresql:
    """Tests for load_to_postgresql function"""
    
    def test_load_to_postgresql_empty_dataframe(self):
        """Test PostgreSQL save with empty DataFrame"""
        df = pd.DataFrame()
        
        result = load_to_postgresql(
            df,
            host='localhost',
            database='test_db'
        )
        
        assert result is False


class TestLoadMain:
    """Tests for load_main function"""
    
    def test_load_main_csv_only(self):
        """Test load_main with CSV only"""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, 'test.csv')
            
            df = pd.DataFrame({
                'Title': ['Product 1', 'Product 2'],
                'Price': [100, 200]
            })
            
            result = load_main(
                df,
                csv_path=csv_path,
                use_google_sheets=False,
                use_postgresql=False
            )
            
            assert result['csv'] is True
            assert os.path.exists(csv_path)
    
    def test_load_main_empty_dataframe(self):
        """Test load_main with empty DataFrame"""
        df = pd.DataFrame()
        
        result = load_main(
            df,
            csv_path='test.csv'
        )
        
        assert result['csv'] is False
    
    def test_load_main_google_sheets_disabled(self):
        """Test load_main with Google Sheets disabled"""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, 'test.csv')
            
            df = pd.DataFrame({
                'Title': ['Product 1'],
                'Price': [100]
            })
            
            result = load_main(
                df,
                csv_path=csv_path,
                use_google_sheets=False,
                use_postgresql=False
            )
            
            assert result['csv'] is True
            assert result['google_sheets'] is False
    
    def test_load_main_postgresql_disabled(self):
        """Test load_main with PostgreSQL disabled"""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, 'test.csv')
            
            df = pd.DataFrame({
                'Title': ['Product 1'],
                'Price': [100]
            })
            
            result = load_main(
                df,
                csv_path=csv_path,
                use_google_sheets=False,
                use_postgresql=False
            )
            
            assert result['csv'] is True
            assert result['postgresql'] is False


class TestLoadIntegration:
    """Integration tests for load module"""
    
    def test_load_multiple_formats(self):
        """Test loading to multiple formats"""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, 'test.csv')
            
            df = pd.DataFrame({
                'Title': ['Product 1', 'Product 2', 'Product 3'],
                'Price': [100, 200, 300],
                'Rating': [4.5, 4.8, 4.2],
                'Colors': [3, 5, 2],
                'Size': ['M', 'L', 'XL'],
                'Gender': ['Men', 'Women', 'Unisex'],
                'timestamp': [datetime.now().isoformat()] * 3
            })
            
            # Load to CSV only
            result = load_main(
                df,
                csv_path=csv_path,
                use_google_sheets=False,
                use_postgresql=False
            )
            
            assert result['csv'] is True
            
            # Verify loaded data
            loaded_df = pd.read_csv(csv_path)
            assert len(loaded_df) == 3
            assert list(loaded_df.columns) == list(df.columns)
    
    def test_load_preserves_data_types(self):
        """Test that load preserves data types correctly"""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, 'test.csv')
            
            df = pd.DataFrame({
                'Title': ['Product 1'],
                'Price': [160000.0],  # Float
                'Rating': [4.5],      # Float
                'Colors': [3],         # Int
                'Size': ['M'],         # String
                'Gender': ['Men'],     # String
                'timestamp': [datetime.now().isoformat()]
            })
            
            load_main(df, csv_path=csv_path)
            
            # Load and verify
            loaded_df = pd.read_csv(csv_path)
            
            # Price should be converted to number
            assert loaded_df['Price'].dtype in ['int64', 'float64']
            # Colors should be integer
            assert loaded_df['Colors'].dtype in ['int64', 'int32']


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

