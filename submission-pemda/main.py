"""
ETL Pipeline - Main Module
Orchestrates the Extract, Transform, and Load process
"""

import os
import sys
import logging
from datetime import datetime

# Add utils directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'utils'))

from utils.extract import scrape_main # type: ignore
from utils.transform import transform_data # type: ignore
from utils.load import load_to_csv, load_to_google_sheets, load_to_postgresql # type: ignore

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_etl_pipeline(use_sample_data: bool = False,
                     save_to_csv: bool = True,
                     save_to_google_sheets: bool = False,
                     save_to_postgresql: bool = False,
                     google_sheets_path: str = None,
                     pg_config: dict = None):
    """
    Run the complete ETL pipeline.
    
    Args:
        use_sample_data: Use sample data instead of scraping
        save_to_csv: Save to CSV file
        save_to_google_sheets: Save to Google Sheets
        save_to_postgresql: Save to PostgreSQL
        google_sheets_path: Path to Google service account JSON
        pg_config: PostgreSQL configuration dictionary
        
    Returns:
        Dictionary with pipeline results
    """
    results = {
        'extract': False,
        'transform': False,
        'load': {
            'csv': False,
            'google_sheets': False,
            'postgresql': False
        }
    }
    
    try:
        # ===================
        # EXTRACT STAGE
        # ===================
        logger.info("=" * 50)
        logger.info("Starting ETL Pipeline - Extract Stage")
        logger.info("=" * 50)
        
        if use_sample_data:
            logger.info("Using sample data for testing...")
            from utils.extract import get_sample_data # type: ignore
            df = get_sample_data()
        else:
            logger.info("Scraping data from fashion-studio.dicoding.dev...")
            df = scrape_main()
        
        if df is not None and not df.empty:
            results['extract'] = True
            logger.info(f"Extracted {len(df)} products")
        else:
            logger.warning("No data extracted, using sample data...")
            df = get_sample_data()
            results['extract'] = True
        
        # ===================
        # TRANSFORM STAGE
        # ===================
        logger.info("=" * 50)
        logger.info("Starting ETL Pipeline - Transform Stage")
        logger.info("=" * 50)
        
        df_transformed = transform_data(df)
        
        if df_transformed is not None and not df_transformed.empty:
            results['transform'] = True
            logger.info(f"Transformed {len(df_transformed)} products")
        else:
            logger.error("Transformation failed or resulted in empty DataFrame")
            return results
        
        # ===================
        # LOAD STAGE
        # ===================
        logger.info("=" * 50)
        logger.info("Starting ETL Pipeline - Load Stage")
        logger.info("=" * 50)
        
        # Define output paths
        output_dir = os.path.dirname(os.path.abspath(__file__))
        csv_path = os.path.join(output_dir, 'products.csv')
        
        # Load to CSV
        if save_to_csv:
            results['load']['csv'] = load_to_csv(df_transformed, csv_path)
        
        # Load to Google Sheets
        if save_to_google_sheets and google_sheets_path:
            results['load']['google_sheets'] = load_to_google_sheets(
                df_transformed,
                google_sheets_path
            )
        
        # Load to PostgreSQL
        if save_to_postgresql and pg_config:
            results['load']['postgresql'] = load_to_postgresql(
                df_transformed,
                **pg_config
            )
        
        # ===================
        # SUMMARY
        # ===================
        logger.info("=" * 50)
        logger.info("ETL Pipeline Summary")
        logger.info("=" * 50)
        logger.info(f"Extract: {'SUCCESS' if results['extract'] else 'FAILED'}")
        logger.info(f"Transform: {'SUCCESS' if results['transform'] else 'FAILED'}")
        logger.info(f"Load - CSV: {'SUCCESS' if results['load']['csv'] else 'FAILED'}")
        logger.info(f"Load - Google Sheets: {'SUCCESS' if results['load']['google_sheets'] else 'FAILED'}")
        logger.info(f"Load - PostgreSQL: {'SUCCESS' if results['load']['postgresql'] else 'FAILED'}")
        
        return results
        
    except Exception as e:
        logger.error(f"Error in ETL pipeline: {e}")
        return results


def main():
    """
    Main entry point for the ETL pipeline.
    """
    # Get project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Check for Google Sheets API credentials
    google_sheets_path = os.path.join(project_dir, 'google-sheets-api.json')
    use_google_sheets = os.path.exists(google_sheets_path)
    
    # PostgreSQL configuration (can be set via environment variables)
    pg_config = {
        'host': os.environ.get('PG_HOST', 'localhost'),
        'port': int(os.environ.get('PG_PORT', 5432)),
        'database': os.environ.get('PG_DATABASE', 'fashion_db'),
        'username': os.environ.get('PG_USERNAME', 'postgres'),
        'password': os.environ.get('PG_PASSWORD', ''),
        'table_name': 'fashion_products'
    }
    use_postgresql = all([
        pg_config['host'] != 'localhost' or os.environ.get('PG_HOST'),
        pg_config['password'] != '' or os.environ.get('PG_PASSWORD')
    ])
    
    # Run pipeline with all outputs
    results = run_etl_pipeline(
        use_sample_data=False,  # Set to False to scrape actual data from website
        save_to_csv=True,
        save_to_google_sheets=use_google_sheets,
        google_sheets_path=google_sheets_path if use_google_sheets else None,
        save_to_postgresql=use_postgresql,
        pg_config=pg_config if use_postgresql else None
    )
    
    # Print results
    print("\n" + "=" * 50)
    print("ETL Pipeline Completed")
    print("=" * 50)
    print(f"Results: {results}")
    
    return results


if __name__ == "__main__":
    main()

