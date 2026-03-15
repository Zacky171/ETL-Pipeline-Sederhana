"""
Unit Tests for Transform Module
"""

import pytest
import pandas as pd
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.transform import ( # type: ignore
    convert_price_to_idr,
    clean_rating,
    clean_colors,
    clean_size,
    clean_gender,
    clean_title,
    remove_duplicates,
    remove_null_values,
    remove_invalid_data,
    transform_data
)


class TestConvertPriceToIdr:
    """Tests for convert_price_to_idr function"""
    
    def test_convert_price_string(self):
        """Test converting string price to IDR"""
        result = convert_price_to_idr("10")
        assert result == 160000
    
    def test_convert_price_float(self):
        """Test converting float price to IDR"""
        result = convert_price_to_idr(10.0)
        assert result == 160000
    
    def test_convert_price_decimal(self):
        """Test converting decimal price to IDR"""
        result = convert_price_to_idr("19.99")
        assert result == 319840
    
    def test_convert_price_invalid(self):
        """Test converting invalid price returns 0"""
        result = convert_price_to_idr("invalid")
        assert result == 0
    
    def test_convert_price_none(self):
        """Test converting None returns 0"""
        result = convert_price_to_idr(None)
        assert result == 0
    
    def test_convert_price_nan(self):
        """Test converting NaN returns 0"""
        result = convert_price_to_idr(float('nan'))
        assert result == 0


class TestCleanRating:
    """Tests for clean_rating function"""
    
    def test_clean_rating_string(self):
        """Test cleaning string rating"""
        result = clean_rating("4.5")
        assert result == 4.5
    
    def test_clean_rating_float(self):
        """Test cleaning float rating"""
        result = clean_rating(4.5)
        assert result == 4.5
    
    def test_clean_rating_with_text(self):
        """Test cleaning rating with text like '4.8 / 5'"""
        result = clean_rating("4.8 / 5")
        assert result == 4.8
    
    def test_clean_rating_invalid(self):
        """Test cleaning invalid rating returns 0"""
        result = clean_rating("Invalid Rating")
        assert result == 0
    
    def test_clean_rating_none(self):
        """Test cleaning None returns 0"""
        result = clean_rating(None)
        assert result == 0


class TestCleanColors:
    """Tests for clean_colors function"""
    
    def test_clean_colors_string_number(self):
        """Test cleaning colors from string number"""
        result = clean_colors("3")
        assert result == 3
    
    def test_clean_colors_with_text(self):
        """Test cleaning colors with text like '3 Colors'"""
        result = clean_colors("3 Colors")
        assert result == 3
    
    def test_clean_colors_integer(self):
        """Test cleaning integer colors"""
        result = clean_colors(5)
        assert result == 5
    
    def test_clean_colors_none(self):
        """Test cleaning None returns 0"""
        result = clean_colors(None)
        assert result == 0


class TestCleanSize:
    """Tests for clean_size function"""
    
    def test_clean_size_simple(self):
        """Test cleaning simple size"""
        result = clean_size("M")
        assert result == "M"
    
    def test_clean_size_with_prefix(self):
        """Test cleaning size with 'Size: ' prefix"""
        result = clean_size("Size: M")
        assert result == "M"
    
    def test_clean_size_with_colon(self):
        """Test cleaning size with 'Size :' prefix"""
        result = clean_size("Size : L")
        assert result == "L"
    
    def test_clean_size_none(self):
        """Test cleaning None returns Unknown"""
        result = clean_size(None)
        assert result == "Unknown"


class TestCleanGender:
    """Tests for clean_gender function"""
    
    def test_clean_gender_simple(self):
        """Test cleaning simple gender"""
        result = clean_gender("Men")
        assert result == "Men"
    
    def test_clean_gender_with_prefix(self):
        """Test cleaning gender with 'Gender: ' prefix"""
        result = clean_gender("Gender: Men")
        assert result == "Men"
    
    def test_clean_gender_none(self):
        """Test cleaning None returns Unknown"""
        result = clean_gender(None)
        assert result == "Unknown"


class TestCleanTitle:
    """Tests for clean_title function"""
    
    def test_clean_title_normal(self):
        """Test cleaning normal title"""
        result = clean_title("T-Shirt")
        assert result == "T-Shirt"
    
    def test_clean_title_unknown_product(self):
        """Test cleaning unknown product title"""
        result = clean_title("Unknown Product")
        assert result == "Unknown Product"
    
    def test_clean_title_invalid(self):
        """Test cleaning invalid title"""
        result = clean_title("Invalid Product")
        assert result == "Unknown Product"
    
    def test_clean_title_none(self):
        """Test cleaning None returns Unknown Product"""
        result = clean_title(None)
        assert result == "Unknown Product"


class TestRemoveDuplicates:
    """Tests for remove_duplicates function"""
    
    def test_remove_duplicates_basic(self):
        """Test removing duplicate rows"""
        df = pd.DataFrame({
            'A': [1, 2, 2, 3],
            'B': ['a', 'b', 'b', 'c']
        })
        result = remove_duplicates(df)
        assert len(result) == 3
    
    def test_remove_duplicates_empty(self):
        """Test removing duplicates from empty DataFrame"""
        df = pd.DataFrame()
        result = remove_duplicates(df)
        assert len(result) == 0


class TestRemoveNullValues:
    """Tests for remove_null_values function"""
    
    def test_remove_null_values_basic(self):
        """Test removing null values"""
        df = pd.DataFrame({
            'Title': ['Product 1', None, 'Product 3'],
            'Price': [100, 200, 300]
        })
        result = remove_null_values(df)
        assert len(result) == 2
    
    def test_remove_null_values_empty_string(self):
        """Test removing empty strings"""
        df = pd.DataFrame({
            'Title': ['Product 1', '', 'Product 3'],
            'Price': [100, 200, 300]
        })
        result = remove_null_values(df)
        assert len(result) == 2


class TestRemoveInvalidData:
    """Tests for remove_invalid_data function"""
    
    def test_remove_invalid_data_title(self):
        """Test removing invalid titles"""
        df = pd.DataFrame({
            'Title': ['Product 1', 'Unknown Product', 'Product 3'],
            'Price': [100, 200, 300]
        })
        result = remove_invalid_data(df)
        assert 'Unknown Product' not in result['Title'].values
    
    def test_remove_invalid_data_price(self):
        """Test removing invalid prices"""
        df = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': [100, -50]
        })
        result = remove_invalid_data(df)
        assert all(pd.to_numeric(result['Price'], errors='coerce') > 0)


class TestTransformData:
    """Tests for transform_data function"""
    
    def test_transform_data_basic(self):
        """Test basic data transformation"""
        df = pd.DataFrame({
            'Title': ['T-Shirt', 'Pants'],
            'Price': ['10', '20'],
            'Rating': ['4.5', '4.8'],
            'Colors': ['3', '2'],
            'Size': ['M', 'L'],
            'Gender': ['Men', 'Women']
        })
        
        result = transform_data(df)
        
        # Check price conversion (column name is lowercase after transform)
        assert result['price'].iloc[0] == 160000
        assert result['price'].iloc[1] == 320000
        
        # Check rating conversion
        assert result['rating'].iloc[0] == 4.5
        assert result['rating'].iloc[1] == 4.8
        
        # Check colors conversion
        assert result['colors'].iloc[0] == 3
        assert result['colors'].iloc[1] == 2
    
    def test_transform_data_with_prefixes(self):
        """Test transformation with prefixes"""
        df = pd.DataFrame({
            'Title': ['T-Shirt'],
            'Price': ['$19.99'],
            'Rating': ['4.5 / 5'],
            'Colors': ['3 Colors'],
            'Size': ['Size: M'],
            'Gender': ['Gender: Men']
        })
        
        result = transform_data(df)
        
        assert result['size'].iloc[0] == 'M'
        assert result['gender'].iloc[0] == 'Men'
    
    def test_transform_data_empty_dataframe(self):
        """Test transformation with empty DataFrame"""
        df = pd.DataFrame()
        result = transform_data(df)
        assert result.empty
    
    def test_transform_data_has_timestamp(self):
        """Test that transformed data has timestamp"""
        df = pd.DataFrame({
            'Title': ['T-Shirt'],
            'Price': ['10'],
            'Rating': ['4.5'],
            'Colors': ['3'],
            'Size': ['M'],
            'Gender': ['Men']
        })
        
        result = transform_data(df)
        assert 'timestamp' in result.columns
    
    def test_transform_data_no_duplicates(self):
        """Test that transformed data has no duplicates"""
        df = pd.DataFrame({
            'Title': ['T-Shirt', 'T-Shirt', 'Pants'],
            'Price': ['10', '10', '20'],
            'Rating': ['4.5', '4.5', '4.8'],
            'Colors': ['3', '3', '2'],
            'Size': ['M', 'M', 'L'],
            'Gender': ['Men', 'Men', 'Women']
        })
        
        result = transform_data(df)
        assert len(result) == 2  # Should remove duplicate


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

