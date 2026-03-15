"""
ETL Pipeline - Load Module
Load transformed data into various repositories (CSV, Google Sheets, PostgreSQL)
"""

import pandas as pd # type: ignore
import os
import logging
from datetime import datetime
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_to_csv(df: pd.DataFrame, filepath: str) -> bool:
    """
    Save DataFrame to CSV file.
    
    Args:
        df: DataFrame to save
        filepath: Path to save the CSV file
        
    Returns:
        True if successful, False otherwise
    """
    try:
        if df is None or df.empty:
            logger.warning("DataFrame is empty, nothing to save to CSV")
            return False
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Save to CSV
        df.to_csv(filepath, index=False)
        logger.info(f"Successfully saved {len(df)} rows to {filepath}")
        return True
        
    except Exception as e:
        logger.error(f"Error saving to CSV: {e}")
        return False


def load_to_google_sheets(df: pd.DataFrame, 
                          service_account_path: str,
                          spreadsheet_title: str = "Fashion Products Data") -> bool:
    """
    Save DataFrame to Google Sheets.
    
    Args:
        df: DataFrame to save
        service_account_path: Path to Google service account JSON file
        spreadsheet_title: Title of the spreadsheet to create/update
        
    Returns:
        True if successful, False otherwise
    """
    try:
        import gspread # type: ignore
        from google.oauth2 import service_account # type: ignore
        
        if df is None or df.empty:
            logger.warning("DataFrame is empty, nothing to save to Google Sheets")
            return False
        
        # Authenticate using service account
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]
        
        credentials = service_account.Credentials.from_service_account_file(
            service_account_path, 
            scopes=scopes
        )
        
        gc = gspread.authorize(credentials)
        
        # Try to open existing spreadsheet or create new one
        try:
            spreadsheet = gc.open(spreadsheet_title)
            logger.info(f"Opened existing spreadsheet: {spreadsheet_title}")
        except gspread.SpreadsheetNotFound:
            spreadsheet = gc.create(spreadsheet_title)
            logger.info(f"Created new spreadsheet: {spreadsheet_title}")
        
        # Select first worksheet or create new one
        try:
            worksheet = spreadsheet.sheet1
            # Clear existing data
            worksheet.clear()
        except Exception:
            worksheet = spreadsheet.add_worksheet(title="Sheet1", rows=len(df)+1, cols=len(df.columns))
        
        # Convert DataFrame to list of lists
        data = [df.columns.tolist()] + df.values.tolist()
        
        # Update worksheet with data
        worksheet.update(data)
        
        # Make the spreadsheet public with editor access
        try:
            spreadsheet.share('', perm_type='anyone', role='writer')
            logger.info("Spreadsheet shared with 'Anyone with the link' as EDITOR")
        except Exception as e:
            logger.warning(f"Could not share spreadsheet: {e}")
        
        logger.info(f"Successfully saved {len(df)} rows to Google Sheets")
        return True
        
    except FileNotFoundError:
        logger.error(f"Service account file not found: {service_account_path}")
        return False
    except ImportError:
        logger.error("gspread or google-auth not installed. Run: pip install gspread google-auth")
        return False
    except Exception as e:
        logger.error(f"Error saving to Google Sheets: {e}")
        return False


def load_to_postgresql(df: pd.DataFrame,
                       host: str = "localhost",
                       port: int = 5432,
                       database: str = "fashion_db",
                       username: str = "postgres",
                       password: str = "",
                       table_name: str = "fashion_products") -> bool:
    """
    Save DataFrame to PostgreSQL database.
    
    Args:
        df: DataFrame to save
        host: PostgreSQL host
        port: PostgreSQL port
        database: Database name
        username: PostgreSQL username
        password: PostgreSQL password
        table_name: Table name to create/update
        
    Returns:
        True if successful, False otherwise
    """
    try:
        import psycopg2 # type: ignore
        from psycopg2 import sql # type: ignore
        
        if df is None or df.empty:
            logger.warning("DataFrame is empty, nothing to save to PostgreSQL")
            return False
        
        # Connect to PostgreSQL
        conn = psycopg2.connect(
            host=host,
            port=port,
            database=database,
            user=username,
            password=password
        )
        
        cursor = conn.cursor()
        
        # Create table if it doesn't exist
        columns = []
        for col in df.columns:
            # Map pandas types to PostgreSQL types
            dtype = df[col].dtype
            if dtype == 'int64' or dtype == 'int32':
                pg_type = 'INTEGER'
            elif dtype == 'float64' or dtype == 'float32':
                pg_type = 'REAL'
            elif dtype == 'object':
                pg_type = 'TEXT'
            elif dtype == 'bool':
                pg_type = 'BOOLEAN'
            else:
                pg_type = 'TEXT'
            columns.append(f'"{col}" {pg_type}')
        
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            id SERIAL PRIMARY KEY,
            {', '.join(columns)},
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        cursor.execute(create_table_query)
        conn.commit()
        
        # Insert data
        for _, row in df.iterrows():
            placeholders = ', '.join(['%s'] * len(row))
            columns_str = ', '.join([f'"{col}"' for col in df.columns])
            
            insert_query = f"""
            INSERT INTO {table_name} ({columns_str})
            VALUES ({placeholders})
            """
            
            cursor.execute(insert_query, tuple(row.values))
        
        conn.commit()
        
        # Close connection
        cursor.close()
        conn.close()
        
        logger.info(f"Successfully saved {len(df)} rows to PostgreSQL table: {table_name}")
        return True
        
    except ImportError:
        logger.error("psycopg2 not installed. Run: pip install psycopg2-binary")
        return False
    except Exception as e:
        logger.error(f"Error saving to PostgreSQL: {e}")
        return False


def load_main(df: pd.DataFrame,
              csv_path: str = None,
              use_google_sheets: bool = False,
              google_sheets_path: str = None,
              use_postgresql: bool = False,
              pg_config: dict = None) -> dict:
    """
    Main function to load data to all specified repositories.
    
    Args:
        df: DataFrame to load
        csv_path: Path to save CSV file
        use_google_sheets: Whether to save to Google Sheets
        google_sheets_path: Path to Google service account JSON
        use_postgresql: Whether to save to PostgreSQL
        pg_config: PostgreSQL connection config dict
        
    Returns:
        Dictionary with results for each repository
    """
    results = {
        'csv': False,
        'google_sheets': False,
        'postgresql': False
    }
    
    try:
        # Load to CSV
        if csv_path:
            results['csv'] = load_to_csv(df, csv_path)
        
        # Load to Google Sheets
        if use_google_sheets and google_sheets_path:
            results['google_sheets'] = load_to_google_sheets(df, google_sheets_path)
        
        # Load to PostgreSQL
        if use_postgresql and pg_config:
            results['postgresql'] = load_to_postgresql(
                df,
                host=pg_config.get('host', 'localhost'),
                port=pg_config.get('port', 5432),
                database=pg_config.get('database', 'fashion_db'),
                username=pg_config.get('username', 'postgres'),
                password=pg_config.get('password', ''),
                table_name=pg_config.get('table_name', 'fashion_products')
            )
        
        # Summary
        successful = sum(results.values())
        total = sum([bool(csv_path), use_google_sheets, use_postgresql])
        
        logger.info(f"Load complete: {successful}/{total} repositories updated successfully")
        
        return results
        
    except Exception as e:
        logger.error(f"Error in load_main: {e}")
        return results


if __name__ == "__main__":
    # Test the load module
    print("Testing load module...")
    
    # Create sample data
    sample_data = {
        'Title': ['Product 1', 'Product 2', 'Product 3'],
        'Price': [160000, 320000, 480000],
        'Rating': [4.5, 4.8, 4.2],
        'Colors': [3, 5, 2],
        'Size': ['M', 'L', 'XL'],
        'Gender': ['Men', 'Women', 'Unisex'],
        'timestamp': [datetime.now().isoformat()] * 3
    }
    
    df = pd.DataFrame(sample_data)
    
    # Test CSV save
    csv_result = load_to_csv(df, "test_output.csv")
    print(f"CSV save result: {csv_result}")

