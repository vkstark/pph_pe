"""
SQL Database Loader - Bengaluru Housing Dataset
This script loads the feature-engineered data into MySQL/PostgreSQL database
"""

import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from datetime import datetime
import os
import warnings
warnings.filterwarnings('ignore')

class SQLLoader:
    """SQL database loader for Bengaluru housing dataset"""

    def __init__(self, csv_path):
        self.csv_path = csv_path
        self.df = None
        self.engine = None
        self.db_type = None

    def create_connection_string(self):
        """Create database connection string"""
        print("="*80)
        print("STEP 1: CREATING DATABASE CONNECTION")
        print("="*80)

        # Use SQLite for demo purposes
        # For production, replace with MySQL/PostgreSQL connection string
        connection_string = "sqlite:////home/user/pph_pe/data/bengaluru_housing.db"
        self.db_type = 'sqlite'

        print("Using SQLite database (replace with MySQL/PostgreSQL for production)")
        return connection_string

    def connect_to_database(self):
        """Connect to the database"""
        try:
            connection_string = self.create_connection_string()
            self.engine = create_engine(connection_string, echo=False)

            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print(f"✓ Connected to {self.db_type.upper()} database successfully")

        except Exception as e:
            print(f"✗ Database connection failed: {str(e)}")
            raise

    def load_csv_data(self):
        """Load data from CSV"""
        print("\n" + "="*80)
        print("STEP 2: LOADING CSV DATA")
        print("="*80)

        self.df = pd.read_csv(self.csv_path)

        # Convert date columns
        self.df['Inquiry_Date'] = pd.to_datetime(self.df['Inquiry_Date'])

        print(f"✓ CSV data loaded successfully")
        print(f"  Records: {len(self.df):,}")
        print(f"  Columns: {len(self.df.columns)}")

    def prepare_data_for_sql(self):
        """Prepare data for SQL insertion"""
        print("\n" + "="*80)
        print("STEP 3: PREPARING DATA FOR SQL")
        print("="*80)

        # Create a copy for SQL insertion
        sql_df = self.df.copy()

        # Convert column names to lowercase and replace spaces with underscores
        sql_df.columns = [col.lower().replace(' ', '_') for col in sql_df.columns]

        # Handle categorical columns - convert to string
        categorical_cols = sql_df.select_dtypes(include=['category']).columns
        for col in categorical_cols:
            sql_df[col] = sql_df[col].astype(str)

        # Replace NaN with None for SQL NULL
        sql_df = sql_df.where(pd.notna(sql_df), None)

        print(f"✓ Data prepared for SQL insertion")
        print(f"  Columns renamed to SQL-friendly format")
        print(f"  Categorical columns converted to strings")
        print(f"  NaN values replaced with NULL")

        return sql_df

    def create_table_schema(self, sql_df):
        """Create table schema if it doesn't exist"""
        print("\n" + "="*80)
        print("STEP 4: CREATING TABLE SCHEMA")
        print("="*80)

        # Drop table if exists (for fresh start)
        with self.engine.connect() as conn:
            conn.execute(text("DROP TABLE IF EXISTS housing_data"))
            conn.commit()
            print("✓ Existing table dropped (if any)")

        # Let SQLAlchemy infer the schema
        # For production, use the schema.sql file
        print("✓ Table schema will be created automatically during data insertion")

    def insert_data(self, sql_df):
        """Insert data into SQL table"""
        print("\n" + "="*80)
        print("STEP 5: INSERTING DATA INTO DATABASE")
        print("="*80)

        start_time = datetime.now()

        try:
            # Insert data in chunks for better performance
            chunk_size = 5000
            total_chunks = (len(sql_df) // chunk_size) + 1

            print(f"Inserting {len(sql_df):,} records in {total_chunks} chunks...")

            sql_df.to_sql(
                name='housing_data',
                con=self.engine,
                if_exists='replace',
                index=False,
                chunksize=chunk_size,
                method='multi'
            )

            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            print(f"✓ Data inserted successfully")
            print(f"  Time taken: {duration:.2f} seconds")
            print(f"  Records/second: {len(sql_df)/duration:.0f}")

        except Exception as e:
            print(f"✗ Data insertion failed: {str(e)}")
            raise

    def validate_data(self):
        """Validate the inserted data"""
        print("\n" + "="*80)
        print("STEP 6: VALIDATING INSERTED DATA")
        print("="*80)

        with self.engine.connect() as conn:
            # Count records
            result = conn.execute(text("SELECT COUNT(*) as count FROM housing_data"))
            count = result.fetchone()[0]
            print(f"✓ Total records in database: {count:,}")

            # Sample data
            result = conn.execute(text("SELECT * FROM housing_data LIMIT 5"))
            rows = result.fetchall()
            print(f"✓ Sample records retrieved: {len(rows)}")

            # Basic aggregations
            result = conn.execute(text("""
                SELECT
                    COUNT(*) as total_records,
                    SUM(CASE WHEN booking_flag = 1 THEN 1 ELSE 0 END) as total_bookings,
                    ROUND(AVG(ticket_price_cr), 2) as avg_price,
                    ROUND(SUM(ticket_price_cr), 2) as total_sales
                FROM housing_data
            """))
            stats = result.fetchone()
            print(f"\n  Database Statistics:")
            print(f"  - Total Records: {stats[0]:,}")
            print(f"  - Total Bookings: {stats[1]:,}")
            print(f"  - Avg Ticket Price: ₹{stats[2]:.2f} Cr")
            print(f"  - Total Sales: ₹{stats[3]:,.2f} Cr")

    def create_summary_tables(self):
        """Create and populate summary tables"""
        print("\n" + "="*80)
        print("STEP 7: CREATING SUMMARY TABLES")
        print("="*80)

        try:
            with self.engine.connect() as conn:
                # Builder Summary
                print("Creating builder_summary table...")
                conn.execute(text("DROP TABLE IF EXISTS builder_summary"))
                conn.execute(text("""
                    CREATE TABLE builder_summary AS
                    SELECT
                        builder,
                        COUNT(*) as total_projects,
                        ROUND(SUM(ticket_price_cr), 2) as total_sales_cr,
                        ROUND(AVG(ticket_price_cr), 2) as avg_ticket_price_cr,
                        SUM(booking_flag) as total_bookings,
                        ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
                        ROUND(AVG(amenity_score), 2) as avg_amenity_score
                    FROM housing_data
                    GROUP BY builder
                    ORDER BY total_sales_cr DESC
                """))
                conn.commit()
                print("✓ builder_summary table created")

                # Market Summary
                print("Creating market_summary table...")
                conn.execute(text("DROP TABLE IF EXISTS market_summary"))
                conn.execute(text("""
                    CREATE TABLE market_summary AS
                    SELECT
                        micro_market,
                        COUNT(*) as total_projects,
                        ROUND(SUM(ticket_price_cr), 2) as total_sales_cr,
                        ROUND(AVG(ticket_price_cr), 2) as avg_ticket_price_cr,
                        SUM(booking_flag) as total_bookings,
                        ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
                        ROUND(AVG(amenity_score), 2) as avg_amenity_score
                    FROM housing_data
                    GROUP BY micro_market
                    ORDER BY total_sales_cr DESC
                """))
                conn.commit()
                print("✓ market_summary table created")

                # Configuration Summary
                print("Creating configuration_summary table...")
                conn.execute(text("DROP TABLE IF EXISTS configuration_summary"))
                conn.execute(text("""
                    CREATE TABLE configuration_summary AS
                    SELECT
                        configuration,
                        COUNT(*) as total_projects,
                        ROUND(SUM(ticket_price_cr), 2) as total_sales_cr,
                        ROUND(AVG(ticket_price_cr), 2) as avg_ticket_price_cr,
                        ROUND(AVG(price_per_sqft), 2) as avg_price_per_sqft,
                        SUM(booking_flag) as total_bookings,
                        ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate
                    FROM housing_data
                    GROUP BY configuration
                    ORDER BY total_sales_cr DESC
                """))
                conn.commit()
                print("✓ configuration_summary table created")

                print("\n✓ All summary tables created successfully")

        except Exception as e:
            print(f"⚠ Summary table creation failed: {str(e)}")
            print("  This is not critical - main data is loaded successfully")

    def export_sample_queries(self):
        """Export sample SQL queries to file"""
        print("\n" + "="*80)
        print("STEP 8: EXPORTING SAMPLE QUERIES")
        print("="*80)

        queries_file = '/home/user/pph_pe/sql_scripts/queries.sql'

        sample_queries = """-- ============================================================================
-- Bengaluru Housing - Sample SQL Queries
-- ============================================================================

-- 1. Basic Data Exploration
-- ----------------------------------------------------------------------------

-- Total records
SELECT COUNT(*) as total_records FROM housing_data;

-- Booking status distribution
SELECT
    booking_status,
    COUNT(*) as count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM housing_data), 2) as percentage
FROM housing_data
GROUP BY booking_status
ORDER BY count DESC;

-- 2. Builder Performance Analysis
-- ----------------------------------------------------------------------------

-- Top 10 builders by total sales
SELECT
    builder,
    COUNT(*) as total_projects,
    ROUND(SUM(ticket_price_cr), 2) as total_sales_cr,
    ROUND(AVG(ticket_price_cr), 2) as avg_ticket_cr,
    SUM(booking_flag) as total_bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate
FROM housing_data
GROUP BY builder
ORDER BY total_sales_cr DESC
LIMIT 10;

-- Builders with highest booking rates (min 100 projects)
SELECT
    builder,
    COUNT(*) as total_projects,
    SUM(booking_flag) as total_bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
    ROUND(AVG(amenity_score), 2) as avg_amenity_score
FROM housing_data
GROUP BY builder
HAVING COUNT(*) >= 100
ORDER BY booking_rate DESC
LIMIT 10;

-- 3. Micro Market Analysis
-- ----------------------------------------------------------------------------

-- Top markets by activity
SELECT
    micro_market,
    COUNT(*) as total_projects,
    ROUND(SUM(ticket_price_cr), 2) as total_sales_cr,
    ROUND(AVG(ticket_price_cr), 2) as avg_price_cr,
    SUM(booking_flag) as bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate
FROM housing_data
GROUP BY micro_market
ORDER BY total_projects DESC
LIMIT 10;

-- Markets with highest booking conversion
SELECT
    micro_market,
    COUNT(*) as inquiries,
    SUM(booking_flag) as bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as conversion_rate,
    ROUND(AVG(ticket_price_cr), 2) as avg_price
FROM housing_data
GROUP BY micro_market
HAVING COUNT(*) >= 100
ORDER BY conversion_rate DESC
LIMIT 10;

-- 4. Configuration Demand Analysis
-- ----------------------------------------------------------------------------

-- Configuration popularity and pricing
SELECT
    configuration,
    COUNT(*) as total_units,
    ROUND(AVG(ticket_price_cr), 2) as avg_price_cr,
    ROUND(AVG(price_per_sqft), 2) as avg_price_sqft,
    SUM(booking_flag) as bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate
FROM housing_data
GROUP BY configuration
ORDER BY total_units DESC;

-- 5. Quarterly Trends
-- ----------------------------------------------------------------------------

-- Quarter-over-quarter performance
SELECT
    purchase_quarter,
    quarter_number,
    financial_year,
    COUNT(*) as total_inquiries,
    SUM(booking_flag) as total_bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
    ROUND(SUM(ticket_price_cr), 2) as total_sales_cr,
    ROUND(AVG(ticket_price_cr), 2) as avg_ticket_cr
FROM housing_data
GROUP BY purchase_quarter, quarter_number, financial_year
ORDER BY quarter_number;

-- 6. Amenity Score Impact
-- ----------------------------------------------------------------------------

-- Booking rate by amenity category
SELECT
    amenity_category,
    COUNT(*) as total_projects,
    SUM(booking_flag) as bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
    ROUND(AVG(ticket_price_cr), 2) as avg_price
FROM housing_data
WHERE amenity_category IS NOT NULL
GROUP BY amenity_category
ORDER BY booking_rate DESC;

-- 7. Sales Channel Performance
-- ----------------------------------------------------------------------------

-- Channel effectiveness
SELECT
    sales_channel,
    COUNT(*) as total_inquiries,
    SUM(booking_flag) as total_bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as conversion_rate,
    ROUND(AVG(ticket_price_cr), 2) as avg_ticket_price
FROM housing_data
GROUP BY sales_channel
ORDER BY conversion_rate DESC;

-- 8. Buyer Type Analysis
-- ----------------------------------------------------------------------------

-- Buyer type preferences and conversion
SELECT
    buyer_type,
    COUNT(*) as total_inquiries,
    SUM(booking_flag) as bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as conversion_rate,
    ROUND(AVG(ticket_price_cr), 2) as avg_ticket_price
FROM housing_data
GROUP BY buyer_type
ORDER BY total_inquiries DESC;

-- 9. Possession Status Impact
-- ----------------------------------------------------------------------------

-- Booking rate by possession status
SELECT
    possession_status,
    COUNT(*) as total_units,
    SUM(booking_flag) as bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate
FROM housing_data
GROUP BY possession_status
ORDER BY booking_rate DESC;

-- 10. Price Analysis
-- ----------------------------------------------------------------------------

-- Price distribution by category
SELECT
    price_category,
    COUNT(*) as units,
    ROUND(MIN(ticket_price_cr), 2) as min_price,
    ROUND(MAX(ticket_price_cr), 2) as max_price,
    ROUND(AVG(ticket_price_cr), 2) as avg_price,
    SUM(booking_flag) as bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate
FROM housing_data
WHERE price_category IS NOT NULL
GROUP BY price_category
ORDER BY avg_price;

-- 11. Premium Properties Analysis
-- ----------------------------------------------------------------------------

-- Premium properties overview
SELECT
    COUNT(*) as total_premium_properties,
    ROUND(AVG(ticket_price_cr), 2) as avg_price,
    ROUND(AVG(amenity_score), 2) as avg_amenity,
    SUM(booking_flag) as bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate
FROM housing_data
WHERE is_premium_property = 1;

-- Top premium properties by investment attractiveness
SELECT
    project_id,
    micro_market,
    builder,
    configuration,
    ticket_price_cr,
    amenity_score,
    investment_attractiveness,
    booking_status
FROM housing_data
WHERE is_premium_property = 1
ORDER BY investment_attractiveness DESC
LIMIT 20;

-- 12. Combined Analysis
-- ----------------------------------------------------------------------------

-- Builder performance in each micro market
SELECT
    builder,
    micro_market,
    COUNT(*) as projects,
    SUM(booking_flag) as bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
    ROUND(AVG(ticket_price_cr), 2) as avg_price
FROM housing_data
GROUP BY builder, micro_market
HAVING COUNT(*) >= 10
ORDER BY projects DESC, booking_rate DESC
LIMIT 20;

-- ============================================================================
-- End of Sample Queries
-- ============================================================================
"""

        with open(queries_file, 'w') as f:
            f.write(sample_queries)

        print(f"✓ Sample queries saved to: {queries_file}")

    def run_loading_pipeline(self):
        """Run the complete SQL loading pipeline"""
        print("\n" + "="*80)
        print("BENGALURU HOUSING - SQL DATABASE LOADING PIPELINE")
        print("="*80)

        start_time = datetime.now()

        try:
            # Execute loading steps
            self.connect_to_database()
            self.load_csv_data()
            sql_df = self.prepare_data_for_sql()
            self.create_table_schema(sql_df)
            self.insert_data(sql_df)
            self.validate_data()
            self.create_summary_tables()
            self.export_sample_queries()

            # Summary
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            print("\n" + "="*80)
            print("SQL DATABASE LOADING COMPLETED SUCCESSFULLY!")
            print("="*80)
            print(f"Database Type: {self.db_type.upper()}")
            print(f"Time taken: {duration:.2f} seconds")
            print(f"Records loaded: {len(self.df):,}")
            print(f"\nDatabase is ready for Power BI connection!")
            print("\nNext Steps:")
            print("→ Connect Power BI to the database")
            print("→ Create interactive dashboards")
            print("→ Build DAX measures and calculated columns")

        except Exception as e:
            print(f"\n✗ Pipeline failed: {str(e)}")
            raise

def main():
    """Main function"""
    csv_path = '/home/user/pph_pe/data/cleaned/bengaluru_housing_final.csv'

    loader = SQLLoader(csv_path)
    loader.run_loading_pipeline()

if __name__ == "__main__":
    main()
