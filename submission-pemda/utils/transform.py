"""
ETL Pipeline - Transform Module
Transform and clean the scraped fashion product data
"""

import re
import pandas as pd # type: ignore
import numpy as np # type: ignore
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Currency conversion rate
USD_TO_IDR = 16000


def convert_price_to_idr(price_value) -> float:
    """
    Convert price from USD to Indonesian Rupiah.
    
    Args:
        price_value: Price in USD (can be string or number)
        
    Returns:
        Price in IDR
    """
    try:
        # Handle NaN and None
        if pd.isna(price_value) or price_value is None:
            return 0.0
        
        # Convert to float if string
        if isinstance(price_value, str):
            # Remove $ sign and any non-numeric characters except dot
            price_value = price_value.replace('$', '').replace(',', '').strip()
            if price_value == '' or price_value.lower() == 'unknown':
                return 0.0
        
        price_float = float(price_value)
        return round(price_float * USD_TO_IDR, 2)
        
    except (ValueError, TypeError) as e:
        logger.warning(f"Error converting price {price_value}: {e}")
        return 0.0


def clean_rating(rating_value) -> float:
    """
    Clean and convert rating to float.
    
    Args:
        rating_value: Rating value (can be string or number)
        
    Returns:
        Rating as float
    """
    try:
        if pd.isna(rating_value) or rating_value is None:
            return 0.0
        
        if isinstance(rating_value, str):
            rating_value = rating_value.strip()
            # Remove "Invalid Rating" or other text
            if 'invalid' in rating_value.lower():
                return 0.0
            # Extract numeric value (e.g., "4.8 / 5" -> 4.8)
            match = re.search(r'[\d.]+', rating_value)
            if match:
                rating_value = match.group()
            else:
                return 0.0
        
        rating_float = float(rating_value)
        # Ensure rating is between 0 and 5
        return min(max(rating_float, 0.0), 5.0)
        
    except (ValueError, TypeError) as e:
        logger.warning(f"Error converting rating {rating_value}: {e}")
        return 0.0


def clean_colors(colors_value) -> int:
    """
    Clean and convert colors to integer.
    
    Args:
        colors_value: Colors value (can be string or number)
        
    Returns:
        Number of colors as integer
    """
    try:
        if pd.isna(colors_value) or colors_value is None:
            return 0
        
        if isinstance(colors_value, str):
            colors_value = colors_value.strip()
            # Remove "Colors" text if present
            colors_value = colors_value.replace('Colors', '').replace('colors', '').strip()
            # Handle "3 Colors" format
            match = re.search(r'\d+', colors_value)
            if match:
                colors_value = match.group()
            else:
                return 0
        
        return int(float(colors_value))
        
    except (ValueError, TypeError) as e:
        logger.warning(f"Error converting colors {colors_value}: {e}")
        return 0


def clean_size(size_value) -> str:
    """
    Clean size value - remove "Size: " prefix and convert to string.
    
    Args:
        size_value: Size value
        
    Returns:
        Cleaned size as string
    """
    try:
        if pd.isna(size_value) or size_value is None:
            return "Unknown"
        
        size_str = str(size_value).strip()
        # Remove "Size: " or "Size :" prefix if present
        size_str = size_str.replace('Size:', '').replace('Size :', '').replace('Size', '').strip()
        
        if size_str == '' or size_str.lower() == 'unknown':
            return "Unknown"
        
        return size_str
        
    except Exception as e:
        logger.warning(f"Error converting size {size_value}: {e}")
        return "Unknown"


def clean_gender(gender_value) -> str:
    """
    Clean gender value - remove "Gender: " prefix and convert to string.
    
    Args:
        gender_value: Gender value
        
    Returns:
        Cleaned gender as string
    """
    try:
        if pd.isna(gender_value) or gender_value is None:
            return "Unknown"
        
        gender_str = str(gender_value).strip()
        # Remove "Gender: " or "Gender :" prefix if present
        gender_str = gender_str.replace('Gender:', '').replace('Gender :', '').replace('Gender', '').strip()
        
        if gender_str == '' or gender_str.lower() == 'unknown':
            return "Unknown"
        
        return gender_str
        
    except Exception as e:
        logger.warning(f"Error converting gender {gender_value}: {e}")
        return "Unknown"


def clean_title(title_value) -> str:
    """
    Clean title value - remove invalid product markers.
    
    Args:
        title_value: Title value
        
    Returns:
        Cleaned title as string
    """
    try:
        if pd.isna(title_value) or title_value is None:
            return "Unknown Product"
        
        title_str = str(title_value).strip()
        
        # Check for invalid product markers
        invalid_markers = [
            'Invalid Product', 
            'Unknown Product',
            'N/A',
            'null',
            ''
        ]
        
        for marker in invalid_markers:
            if title_str.lower() == marker.lower():
                return "Unknown Product"
        
        return title_str
        
    except Exception as e:
        logger.warning(f"Error converting title {title_value}: {e}")
        return "Unknown Product"


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate rows from the DataFrame.
    
    Args:
        df: Input DataFrame
        
    Returns:
        DataFrame with duplicates removed
    """
    try:
        initial_count = len(df)
        df_cleaned = df.drop_duplicates()
        final_count = len(df_cleaned)
        
        if initial_count > final_count:
            logger.info(f"Removed {initial_count - final_count} duplicate rows")
        
        return df_cleaned
        
    except Exception as e:
        logger.error(f"Error removing duplicates: {e}")
        return df


def remove_null_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove rows with null values in critical columns.
    
    Args:
        df: Input DataFrame
        
    Returns:
        DataFrame with null values handled
    """
    try:
        initial_count = len(df)
        
        # Replace empty strings with NaN for consistency
        df_cleaned = df.replace('', np.nan)
        
        # Remove rows with null values in essential columns
        # Check both uppercase and lowercase column names
        essential_columns = ['title', 'Title', 'Price', 'price']
        essential_columns = [col for col in essential_columns if col in df_cleaned.columns]
        
        for col in essential_columns:
            df_cleaned = df_cleaned[df_cleaned[col].notna()]
        
        final_count = len(df_cleaned)
        
        if initial_count > final_count:
            logger.info(f"Removed {initial_count - final_count} rows with null values")
        
        return df_cleaned
        
    except Exception as e:
        logger.error(f"Error removing null values: {e}")
        return df


def remove_anomaly_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove anomaly columns that contain invalid data like image URLs, product links, etc.
    
    Args:
        df: Input DataFrame
        
    Returns:
        DataFrame with anomaly columns removed
    """
    try:
        # List of column names that are considered anomalies
        # These columns contain data like image URLs, product links, etc.
        anomaly_columns = [
            'image', 'image_url', 'img', 'img_url',
            'link', 'url', 'href', 'product_link', 'product_url',
            'thumbnail', 'thumb', 'photo', 'picture',
            'description', 'desc', 'detail', 'details',
            'stock', 'availability', 'in_stock',
            'sku', 'product_id', 'id', 'item_id',
            'category', 'cat', 'brand',
            'original_price', 'old_price', 'sale_price',
            'discount', 'discount_percentage',
            'reviews', 'review_count', 'num_reviews',
            'weight', 'dimensions', 'material',
            'scrape_date', 'crawled_at', 'scraped_at'
        ]
        
        columns_to_drop = []
        for col in df.columns:
            col_lower = col.lower()
            # Check if column name matches any anomaly pattern
            for anomaly in anomaly_columns:
                if anomaly in col_lower:
                    columns_to_drop.append(col)
                    break
        
        if columns_to_drop:
            df = df.drop(columns=columns_to_drop)
            logger.info(f"Removed anomaly columns: {columns_to_drop}")
        
        return df
        
    except Exception as e:
        logger.error(f"Error removing anomaly columns: {e}")
        return df


def remove_invalid_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove rows with invalid data.
    
    Args:
        df: Input DataFrame
        
    Returns:
        DataFrame with invalid data removed
    """
    try:
        initial_count = len(df)
        
        # Remove rows with "Unknown Product" or similar invalid titles
        invalid_titles = ['Unknown Product', 'Invalid Product', 'N/A', 'null']
        
        # Check both uppercase and lowercase column names
        title_col = 'title' if 'title' in df.columns else 'Title' if 'Title' in df.columns else None
        price_col = 'price' if 'price' in df.columns else 'Price' if 'Price' in df.columns else None
        
        if title_col:
            df_cleaned = df[~df[title_col].isin(invalid_titles)]
        else:
            df_cleaned = df
        
        # Remove rows with zero or negative prices
        if price_col:
            df_cleaned = df_cleaned[pd.to_numeric(df_cleaned[price_col], errors='coerce') > 0]
        
        final_count = len(df_cleaned)
        
        if initial_count > final_count:
            logger.info(f"Removed {initial_count - final_count} rows with invalid data")
        
        return df_cleaned
        
    except Exception as e:
        logger.error(f"Error removing invalid data: {e}")
        return df


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Main transformation function that applies all cleaning and conversion operations.
    
    Args:
        df: Input DataFrame with raw scraped data
        
    Returns:
        Transformed DataFrame with clean data
    """
    try:
        logger.info("Starting data transformation...")
        
        if df.empty:
            logger.warning("Input DataFrame is empty")
            return df
        
        # Store original count
        initial_count = len(df)
        
        # Rename columns to lowercase
        df.rename(columns={
            "Title": "title",
            "Price": "price",
            "Rating": "rating",
            "Colors": "colors",
            "Size": "size",
            "Gender": "gender"
        }, inplace=True)
        
        # Format timestamp to YYYY-MM-DD HH:MM:SS
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.strftime("%Y-%m-%d %H:%M:%S")
        
        # Apply transformations to each column
        # Title
        if 'title' in df.columns:
            df['title'] = df['title'].apply(clean_title)
        
        # Price - convert USD to IDR
        if 'price' in df.columns:
            df['price'] = df['price'].apply(convert_price_to_idr)
        
        # Rating - clean and convert to float
        if 'rating' in df.columns:
            df['rating'] = df['rating'].apply(clean_rating)
        
        # Colors - clean and convert to integer
        if 'colors' in df.columns:
            df['colors'] = df['colors'].apply(clean_colors)
        
        # Size - clean and convert to string
        if 'size' in df.columns:
            df['size'] = df['size'].apply(clean_size)
        
        # Gender - clean and convert to string
        if 'gender' in df.columns:
            df['gender'] = df['gender'].apply(clean_gender)
        
        # Ensure timestamp exists
        if 'timestamp' not in df.columns:
            from datetime import datetime
            df['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Remove duplicates
        df = remove_duplicates(df)
        
        # Remove null values
        df = remove_null_values(df)
        
        # Remove anomaly columns (image URLs, product links, etc.)
        df = remove_anomaly_columns(df)
        
        # Remove invalid data
        df = remove_invalid_data(df)
        
        final_count = len(df)
        logger.info(f"Transformation complete. Processed {initial_count} rows, final count: {final_count}")
        
        return df
        
    except Exception as e:
        logger.error(f"Error in transform_data: {e}")
        return df


def transform_main(input_file: str, output_file: str = None) -> pd.DataFrame:
    """
    Main function to transform data from input file.
    
    Args:
        input_file: Path to input CSV file
        output_file: Optional path to save transformed data
        
    Returns:
        Transformed DataFrame
    """
    try:
        logger.info(f"Loading data from {input_file}")
        df = pd.read_csv(input_file)
        
        # Transform the data
        df_transformed = transform_data(df)
        
        # Save to output file if provided
        if output_file:
            df_transformed.to_csv(output_file, index=False)
            logger.info(f"Transformed data saved to {output_file}")
        
        return df_transformed
        
    except Exception as e:
        logger.error(f"Error in transform_main: {e}")
        return pd.DataFrame()


if __name__ == "__main__":
    # Test the transform module
    print("Testing transform module...")
    
    # Create sample data
    sample_data = {
        'Title': ['Test Product', 'Unknown Product', 'T-Shirt'],
        'Price': ['$19.99', 'Invalid', '25.50'],
        'Rating': ['4.5', 'Invalid Rating', '4.8 / 5'],
        'Colors': ['3 Colors', '5', '2'],
        'Size': ['Size: M', 'L', 'XL'],
        'Gender': ['Gender: Men', 'Women', 'Unisex']
    }
    
    df = pd.DataFrame(sample_data)
    print("Original data:")
    print(df)
    
    df_transformed = transform_data(df)
    print("\nTransformed data:")
    print(df_transformed)

