"""
PhonePe Pulse Database Loader Module

This module handles database connections and data loading operations.
"""

import sqlite3
import pandas as pd
from pathlib import Path
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class DatabaseLoader:
    """Handle database operations for PhonePe Pulse data."""

    def __init__(self, db_path: str = "./phonepe_pulse.db"):
        """
        Initialize database loader.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.conn = None
        logger.info(f"Initialized DatabaseLoader with db_path: {db_path}")

    def connect(self):
        """Establish database connection."""
        self.conn = sqlite3.connect(self.db_path)
        logger.info(f"Connected to database: {self.db_path}")
        return self.conn

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")

    def create_schema(self, schema_file: str = "./database/schema_sqlite.sql"):
        """
        Create database schema from SQL file.

        Args:
            schema_file: Path to SQL schema file
        """
        logger.info(f"Creating database schema from {schema_file}")

        with open(schema_file, 'r') as f:
            schema_sql = f.read()

        cursor = self.conn.cursor()
        cursor.executescript(schema_sql)
        self.conn.commit()
        logger.info("Database schema created successfully")

    def load_dataframe(self, df: pd.DataFrame, table_name: str, if_exists: str = 'append'):
        """
        Load pandas DataFrame into database table.

        Args:
            df: DataFrame to load
            table_name: Name of target table
            if_exists: How to behave if table exists ('fail', 'replace', 'append')
        """
        if df.empty:
            logger.warning(f"DataFrame for {table_name} is empty, skipping load")
            return

        logger.info(f"Loading {len(df)} records into {table_name}")
        df.to_sql(table_name, self.conn, if_exists=if_exists, index=False)
        logger.info(f"Successfully loaded data into {table_name}")

    def load_all_data(self, data_dict: Dict[str, pd.DataFrame], if_exists: str = 'replace'):
        """
        Load all DataFrames from dictionary into database.

        Args:
            data_dict: Dictionary mapping table names to DataFrames
            if_exists: How to behave if tables exist
        """
        logger.info(f"Loading {len(data_dict)} tables into database")

        for table_name, df in data_dict.items():
            try:
                self.load_dataframe(df, table_name, if_exists=if_exists)
            except Exception as e:
                logger.error(f"Error loading {table_name}: {e}")
                raise

        logger.info("All data loaded successfully")

    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Execute SQL query and return results as DataFrame.

        Args:
            query: SQL query string

        Returns:
            DataFrame with query results
        """
        return pd.read_sql_query(query, self.conn)

    def get_table_info(self) -> pd.DataFrame:
        """Get information about all tables in database."""
        query = """
        SELECT name, type
        FROM sqlite_master
        WHERE type IN ('table', 'view')
        ORDER BY name;
        """
        return self.execute_query(query)

    def get_row_counts(self) -> pd.DataFrame:
        """Get row counts for all tables."""
        tables_df = self.get_table_info()
        counts = []

        for table in tables_df['name']:
            count_query = f"SELECT COUNT(*) as count FROM {table}"
            count = self.execute_query(count_query).iloc[0]['count']
            counts.append({'table_name': table, 'row_count': count})

        return pd.DataFrame(counts).sort_values('row_count', ascending=False)


def main():
    """Main function to extract and load PhonePe Pulse data."""
    import sys
    sys.path.append('.')

    from src.data_extraction import PhonePeDataExtractor

    # Initialize extractor and loader
    extractor = PhonePeDataExtractor(data_path="./phonepe_data/data")
    loader = DatabaseLoader(db_path="./phonepe_pulse.db")

    try:
        # Connect to database
        loader.connect()

        # Create schema
        print("Creating database schema...")
        loader.create_schema()

        # Extract all data
        print("\nExtracting data from JSON files...")
        all_data = extractor.extract_all_data()

        # Load data into database
        print("\nLoading data into database...")
        loader.load_all_data(all_data, if_exists='replace')

        # Display summary
        print("\n" + "="*70)
        print("DATABASE LOADING SUMMARY")
        print("="*70)
        row_counts = loader.get_row_counts()
        for _, row in row_counts.iterrows():
            print(f"{row['table_name']:40} : {row['row_count']:>10,} records")
        print("="*70)
        print("\nData loading completed successfully!")

    except Exception as e:
        logger.error(f"Error in main process: {e}")
        raise
    finally:
        loader.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    main()
