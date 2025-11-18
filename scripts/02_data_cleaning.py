"""
Data Cleaning and Preprocessing - Bengaluru Housing Dataset
This script handles missing values, normalizes text, and fixes data quality issues
"""

import pandas as pd
import numpy as np
import re
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set display options
pd.set_option('display.max_columns', None)

class DataCleaner:
    """Data cleaning class for Bengaluru housing dataset"""

    def __init__(self, input_path, output_path):
        self.input_path = input_path
        self.output_path = output_path
        self.df = None
        self.cleaning_report = []

    def load_data(self):
        """Load the raw dataset"""
        print("="*80)
        print("STEP 1: LOADING DATA")
        print("="*80)
        self.df = pd.read_csv(self.input_path)
        print(f"✓ Data loaded successfully")
        print(f"  Initial shape: {self.df.shape}")
        print(f"  Initial missing values: {self.df.isnull().sum().sum():,}")
        self.cleaning_report.append(f"Initial dataset: {self.df.shape[0]:,} rows, {self.df.shape[1]} columns")

    def handle_missing_values(self):
        """Handle missing values in the dataset"""
        print("\n" + "="*80)
        print("STEP 2: HANDLING MISSING VALUES")
        print("="*80)

        initial_missing = self.df.isnull().sum().sum()

        # 1. Amenity_Score - Fill with median based on Builder and Configuration
        print("\n1. Handling Amenity_Score...")
        missing_amenity = self.df['Amenity_Score'].isnull().sum()
        if missing_amenity > 0:
            # Fill with median by builder and configuration
            self.df['Amenity_Score'] = self.df.groupby(['Builder', 'Configuration'])['Amenity_Score'].transform(
                lambda x: x.fillna(x.median())
            )
            # If still missing, fill with overall median
            self.df['Amenity_Score'].fillna(self.df['Amenity_Score'].median(), inplace=True)
            print(f"   ✓ Filled {missing_amenity:,} missing Amenity_Score values")
            self.cleaning_report.append(f"Amenity_Score: Filled {missing_amenity:,} values using median imputation")

        # 2. Buyer_Comments - Fill with 'No comments provided'
        print("\n2. Handling Buyer_Comments...")
        missing_comments = self.df['Buyer_Comments'].isnull().sum()
        if missing_comments > 0:
            self.df['Buyer_Comments'].fillna('No comments provided', inplace=True)
            print(f"   ✓ Filled {missing_comments:,} missing Buyer_Comments")
            self.cleaning_report.append(f"Buyer_Comments: Filled {missing_comments:,} values with default text")

        final_missing = self.df.isnull().sum().sum()
        print(f"\n✓ Missing values reduced from {initial_missing:,} to {final_missing:,}")

    def normalize_text_fields(self):
        """Normalize text fields for consistency"""
        print("\n" + "="*80)
        print("STEP 3: NORMALIZING TEXT FIELDS")
        print("="*80)

        text_columns = ['Micro_Market', 'Builder', 'Configuration', 'Possession_Status',
                       'Booking_Status', 'Sales_Channel', 'Buyer_Type', 'Floor_Preference', 'Facing']

        for col in text_columns:
            if col in self.df.columns:
                # Strip whitespace
                self.df[col] = self.df[col].str.strip()

                # Standardize casing (Title Case for most fields)
                if col not in ['Configuration']:  # Keep configuration as-is (e.g., "3BHK")
                    self.df[col] = self.df[col].str.title()

                print(f"   ✓ Normalized {col}")

        self.cleaning_report.append("Text normalization: Standardized all text fields")

    def fix_data_formats(self):
        """Fix data format issues"""
        print("\n" + "="*80)
        print("STEP 4: FIXING DATA FORMATS")
        print("="*80)

        # 1. Ensure numeric columns are properly typed
        numeric_columns = ['Ticket_Price_Cr', 'Super_Builtup_Area', 'Amenity_Score', 'Parking_Slots']
        for col in numeric_columns:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        print("   ✓ Ensured numeric columns have correct data types")

        # 2. Convert Inquiry_Date to datetime
        self.df['Inquiry_Date'] = pd.to_datetime(self.df['Inquiry_Date'], errors='coerce')
        print("   ✓ Converted Inquiry_Date to datetime format")

        # 3. Round numeric values
        self.df['Ticket_Price_Cr'] = self.df['Ticket_Price_Cr'].round(2)
        self.df['Amenity_Score'] = self.df['Amenity_Score'].round(0).astype(int)
        print("   ✓ Rounded numeric values appropriately")

        self.cleaning_report.append("Data formats: Fixed data types and formatting")

    def remove_duplicates(self):
        """Remove duplicate records"""
        print("\n" + "="*80)
        print("STEP 5: REMOVING DUPLICATES")
        print("="*80)

        initial_rows = len(self.df)

        # Remove exact duplicates
        self.df.drop_duplicates(inplace=True)

        # Remove duplicate Project IDs (keep first occurrence)
        duplicate_ids = self.df['Project_ID'].duplicated().sum()
        if duplicate_ids > 0:
            self.df.drop_duplicates(subset=['Project_ID'], keep='first', inplace=True)

        final_rows = len(self.df)
        removed = initial_rows - final_rows

        print(f"   ✓ Removed {removed:,} duplicate records")
        if removed > 0:
            self.cleaning_report.append(f"Duplicates: Removed {removed:,} duplicate records")

    def handle_outliers(self):
        """Handle outliers in numerical columns"""
        print("\n" + "="*80)
        print("STEP 6: HANDLING OUTLIERS")
        print("="*80)

        # For Ticket_Price_Cr, we'll cap extreme values
        Q1 = self.df['Ticket_Price_Cr'].quantile(0.01)
        Q99 = self.df['Ticket_Price_Cr'].quantile(0.99)

        outliers_low = (self.df['Ticket_Price_Cr'] < Q1).sum()
        outliers_high = (self.df['Ticket_Price_Cr'] > Q99).sum()

        # Cap values (not remove, as luxury housing can have high prices)
        initial_outliers = outliers_low + outliers_high
        self.df['Ticket_Price_Cr'] = self.df['Ticket_Price_Cr'].clip(lower=Q1, upper=Q99)

        print(f"   ✓ Capped {initial_outliers:,} outlier values in Ticket_Price_Cr")
        print(f"     - Below 1st percentile: {outliers_low:,}")
        print(f"     - Above 99th percentile: {outliers_high:,}")

        self.cleaning_report.append(f"Outliers: Capped {initial_outliers:,} extreme values")

    def validate_ranges(self):
        """Validate data ranges"""
        print("\n" + "="*80)
        print("STEP 7: VALIDATING DATA RANGES")
        print("="*80)

        validation_issues = 0

        # 1. Amenity Score should be between 0-100
        invalid_amenity = ((self.df['Amenity_Score'] < 0) | (self.df['Amenity_Score'] > 100)).sum()
        if invalid_amenity > 0:
            self.df.loc[self.df['Amenity_Score'] < 0, 'Amenity_Score'] = 0
            self.df.loc[self.df['Amenity_Score'] > 100, 'Amenity_Score'] = 100
            validation_issues += invalid_amenity
            print(f"   ✓ Fixed {invalid_amenity} invalid Amenity_Score values")

        # 2. Parking_Slots should be positive
        invalid_parking = (self.df['Parking_Slots'] < 0).sum()
        if invalid_parking > 0:
            self.df.loc[self.df['Parking_Slots'] < 0, 'Parking_Slots'] = 1
            validation_issues += invalid_parking
            print(f"   ✓ Fixed {invalid_parking} invalid Parking_Slots values")

        # 3. Super_Builtup_Area should be positive
        invalid_area = (self.df['Super_Builtup_Area'] <= 0).sum()
        if invalid_area > 0:
            self.df = self.df[self.df['Super_Builtup_Area'] > 0]
            validation_issues += invalid_area
            print(f"   ✓ Removed {invalid_area} records with invalid Super_Builtup_Area")

        # 4. Ticket_Price should be positive
        invalid_price = (self.df['Ticket_Price_Cr'] <= 0).sum()
        if invalid_price > 0:
            self.df = self.df[self.df['Ticket_Price_Cr'] > 0]
            validation_issues += invalid_price
            print(f"   ✓ Removed {invalid_price} records with invalid Ticket_Price_Cr")

        if validation_issues == 0:
            print("   ✓ All data ranges are valid")
        else:
            self.cleaning_report.append(f"Validation: Fixed/removed {validation_issues} range violations")

    def standardize_categories(self):
        """Standardize categorical values"""
        print("\n" + "="*80)
        print("STEP 8: STANDARDIZING CATEGORIES")
        print("="*80)

        # Standardize configurations (ensure consistent format)
        config_mapping = {
            '2 BHK': '2BHK',
            '2bhk': '2BHK',
            '3 BHK': '3BHK',
            '3bhk': '3BHK',
            '4 BHK': '4BHK',
            '4bhk': '4BHK',
        }

        # Apply mapping if any variations exist
        replacements = 0
        for old, new in config_mapping.items():
            if old in self.df['Configuration'].values:
                self.df['Configuration'].replace(old, new, inplace=True)
                replacements += 1

        print(f"   ✓ Standardized {replacements} configuration values")

        # Display unique values for verification
        print("\n   Category Value Counts:")
        for col in ['Booking_Status', 'Buyer_Type', 'Sales_Channel']:
            unique_count = self.df[col].nunique()
            print(f"   - {col}: {unique_count} unique values")

        self.cleaning_report.append("Categories: Standardized categorical values")

    def save_cleaned_data(self):
        """Save the cleaned dataset"""
        print("\n" + "="*80)
        print("STEP 9: SAVING CLEANED DATA")
        print("="*80)

        # Save to CSV
        self.df.to_csv(self.output_path, index=False)
        print(f"✓ Cleaned data saved to: {self.output_path}")
        print(f"  Final shape: {self.df.shape}")
        print(f"  Final missing values: {self.df.isnull().sum().sum():,}")

        # Save cleaning report
        report_path = '/home/user/pph_pe/documentation/cleaning_report.txt'
        with open(report_path, 'w') as f:
            f.write("DATA CLEANING REPORT\n")
            f.write("="*80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("CLEANING STEPS PERFORMED:\n")
            f.write("-"*80 + "\n")
            for idx, step in enumerate(self.cleaning_report, 1):
                f.write(f"{idx}. {step}\n")
            f.write("\n" + "="*80 + "\n")
            f.write(f"Final dataset: {self.df.shape[0]:,} rows, {self.df.shape[1]} columns\n")
            f.write(f"Data completeness: {((1 - self.df.isnull().sum().sum()/(len(self.df)*len(self.df.columns)))*100):.2f}%\n")

        print(f"✓ Cleaning report saved to: {report_path}")

    def run_cleaning_pipeline(self):
        """Run the complete data cleaning pipeline"""
        print("\n" + "="*80)
        print("BENGALURU HOUSING - DATA CLEANING PIPELINE")
        print("="*80)

        start_time = datetime.now()

        # Execute cleaning steps
        self.load_data()
        self.handle_missing_values()
        self.normalize_text_fields()
        self.fix_data_formats()
        self.remove_duplicates()
        self.handle_outliers()
        self.validate_ranges()
        self.standardize_categories()
        self.save_cleaned_data()

        # Summary
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        print("\n" + "="*80)
        print("DATA CLEANING COMPLETED SUCCESSFULLY!")
        print("="*80)
        print(f"Time taken: {duration:.2f} seconds")
        print(f"Records processed: {len(self.df):,}")
        print(f"Data quality: {((1 - self.df.isnull().sum().sum()/(len(self.df)*len(self.df.columns)))*100):.2f}% complete")
        print("\nNext Steps:")
        print("→ Feature engineering")
        print("→ SQL database loading")

def main():
    """Main function"""
    input_path = '/home/user/pph_pe/data/raw/bengaluru_housing_data.csv'
    output_path = '/home/user/pph_pe/data/cleaned/bengaluru_housing_cleaned.csv'

    cleaner = DataCleaner(input_path, output_path)
    cleaner.run_cleaning_pipeline()

if __name__ == "__main__":
    main()
