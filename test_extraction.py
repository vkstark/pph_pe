"""Quick test of data extraction functionality."""

import sys
sys.path.append('.')

from src.data_extraction import PhonePeDataExtractor
from src.database_loader import DatabaseLoader

print("=" * 70)
print("TESTING PHONEPE PULSE DATA EXTRACTION")
print("=" * 70)

# Test extraction
print("\n1. Testing Data Extractor...")
extractor = PhonePeDataExtractor(data_path="./phonepe_data/data")
print("✓ Extractor initialized successfully")

# Extract a small sample of data
print("\n2. Extracting aggregated transaction data...")
agg_trans = extractor.extract_aggregated_transactions()
print(f"✓ Extracted {len(agg_trans)} transaction records")
print(f"\nSample data:")
print(agg_trans.head())

print("\n3. Extracting aggregated user data...")
agg_user, agg_device = extractor.extract_aggregated_users()
print(f"✓ Extracted {len(agg_user)} user records")
print(f"✓ Extracted {len(agg_device)} device records")

print("\n4. Testing Database Loader...")
loader = DatabaseLoader(db_path="./test_phonepe.db")
loader.connect()
print("✓ Database connection established")

print("\n5. Creating schema...")
loader.create_schema()
print("✓ Schema created successfully")

print("\n6. Loading sample data...")
loader.load_dataframe(agg_trans.head(100), 'aggregated_transaction')
print("✓ Sample data loaded successfully")

print("\n7. Querying data...")
query = "SELECT COUNT(*) as count FROM aggregated_transaction"
result = loader.execute_query(query)
print(f"✓ Query executed: {result['count'].iloc[0]} records in database")

loader.close()

print("\n" + "=" * 70)
print("ALL TESTS PASSED!")
print("=" * 70)
print("\nYou can now run: python src/database_loader.py")
print("to load the complete dataset.")
