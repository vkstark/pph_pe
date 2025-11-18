"""
Exploratory Data Analysis (EDA) - Bengaluru Housing Dataset
This script performs comprehensive EDA on the raw dataset
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set display options
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', 50)

# Set style for visualizations
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def load_data(file_path):
    """Load the dataset"""
    print("="*80)
    print("LOADING DATA")
    print("="*80)
    df = pd.read_csv(file_path)
    print(f"✓ Data loaded successfully")
    print(f"  Shape: {df.shape}")
    print(f"  Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    return df

def basic_info(df):
    """Display basic dataset information"""
    print("\n" + "="*80)
    print("BASIC DATASET INFORMATION")
    print("="*80)

    print("\n1. Column Names and Data Types:")
    print("-" * 80)
    for idx, (col, dtype) in enumerate(df.dtypes.items(), 1):
        print(f"{idx:2d}. {col:25s} : {str(dtype):10s}")

    print(f"\n2. Dataset Shape:")
    print("-" * 80)
    print(f"   Rows: {df.shape[0]:,}")
    print(f"   Columns: {df.shape[1]}")

    print(f"\n3. First 5 Records:")
    print("-" * 80)
    print(df.head())

    print(f"\n4. Last 5 Records:")
    print("-" * 80)
    print(df.tail())

    print(f"\n5. Random Sample (5 records):")
    print("-" * 80)
    print(df.sample(5))

def missing_value_analysis(df):
    """Analyze missing values"""
    print("\n" + "="*80)
    print("MISSING VALUE ANALYSIS")
    print("="*80)

    missing_data = pd.DataFrame({
        'Column': df.columns,
        'Missing_Count': df.isnull().sum(),
        'Missing_Percentage': (df.isnull().sum() / len(df)) * 100,
        'Data_Type': df.dtypes
    }).sort_values('Missing_Count', ascending=False)

    print("\nMissing Values Summary:")
    print("-" * 80)
    print(missing_data[missing_data['Missing_Count'] > 0])

    total_missing = df.isnull().sum().sum()
    total_cells = df.shape[0] * df.shape[1]
    print(f"\n✓ Total missing values: {total_missing:,} ({(total_missing/total_cells)*100:.2f}% of all data)")

    return missing_data

def numerical_analysis(df):
    """Analyze numerical columns"""
    print("\n" + "="*80)
    print("NUMERICAL COLUMNS ANALYSIS")
    print("="*80)

    numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    print(f"\nNumerical columns: {numerical_cols}")

    print("\nStatistical Summary:")
    print("-" * 80)
    print(df[numerical_cols].describe())

    # Additional statistics
    print("\nAdditional Statistics:")
    print("-" * 80)
    for col in numerical_cols:
        print(f"\n{col}:")
        print(f"  Mean: {df[col].mean():.2f}")
        print(f"  Median: {df[col].median():.2f}")
        print(f"  Std Dev: {df[col].std():.2f}")
        print(f"  Min: {df[col].min():.2f}")
        print(f"  Max: {df[col].max():.2f}")
        print(f"  Range: {df[col].max() - df[col].min():.2f}")
        print(f"  Skewness: {df[col].skew():.2f}")
        print(f"  Kurtosis: {df[col].kurtosis():.2f}")

def categorical_analysis(df):
    """Analyze categorical columns"""
    print("\n" + "="*80)
    print("CATEGORICAL COLUMNS ANALYSIS")
    print("="*80)

    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    print(f"\nCategorical columns: {categorical_cols}")

    print("\nUnique Values Count:")
    print("-" * 80)
    for col in categorical_cols:
        unique_count = df[col].nunique()
        print(f"{col:25s}: {unique_count:5d} unique values")

    # Top values for each categorical column
    print("\nTop 5 Values for Each Categorical Column:")
    print("-" * 80)
    for col in categorical_cols:
        print(f"\n{col}:")
        value_counts = df[col].value_counts().head(5)
        for val, count in value_counts.items():
            percentage = (count / len(df)) * 100
            print(f"  {str(val):30s}: {count:6d} ({percentage:5.2f}%)")

def business_insights(df):
    """Generate business insights"""
    print("\n" + "="*80)
    print("BUSINESS INSIGHTS")
    print("="*80)

    # 1. Booking Status Distribution
    print("\n1. Booking Status Distribution:")
    print("-" * 80)
    booking_dist = df['Booking_Status'].value_counts()
    for status, count in booking_dist.items():
        percentage = (count / len(df)) * 100
        print(f"   {status:15s}: {count:6d} ({percentage:5.2f}%)")

    # Booking conversion rate
    if 'Booking_Status' in df.columns:
        booked_count = len(df[df['Booking_Status'] == 'Booked'])
        conversion_rate = (booked_count / len(df)) * 100
        print(f"\n   ✓ Booking Conversion Rate: {conversion_rate:.2f}%")

    # 2. Builder Performance
    print("\n2. Top 10 Builders by Total Sales:")
    print("-" * 80)
    builder_sales = df.groupby('Builder')['Ticket_Price_Cr'].agg(['sum', 'mean', 'count']).sort_values('sum', ascending=False).head(10)
    builder_sales.columns = ['Total_Sales_Cr', 'Avg_Ticket_Cr', 'Projects']
    print(builder_sales)

    # 3. Micro Market Analysis
    print("\n3. Top 10 Micro Markets by Activity:")
    print("-" * 80)
    market_analysis = df.groupby('Micro_Market').agg({
        'Project_ID': 'count',
        'Ticket_Price_Cr': ['sum', 'mean']
    }).sort_values(('Project_ID', 'count'), ascending=False).head(10)
    print(market_analysis)

    # 4. Configuration Demand
    print("\n4. Configuration Demand Analysis:")
    print("-" * 80)
    config_demand = df['Configuration'].value_counts()
    for config, count in config_demand.items():
        percentage = (count / len(df)) * 100
        avg_price = df[df['Configuration'] == config]['Ticket_Price_Cr'].mean()
        print(f"   {config:12s}: {count:6d} ({percentage:5.2f}%) - Avg Price: ₹{avg_price:.2f} Cr")

    # 5. Sales Channel Performance
    print("\n5. Sales Channel Performance:")
    print("-" * 80)
    channel_perf = df.groupby('Sales_Channel')['Booking_Status'].apply(
        lambda x: (x == 'Booked').sum() / len(x) * 100
    ).sort_values(ascending=False)
    for channel, conv_rate in channel_perf.items():
        count = len(df[df['Sales_Channel'] == channel])
        print(f"   {channel:20s}: {conv_rate:5.2f}% conversion ({count:,} inquiries)")

    # 6. Buyer Type Analysis
    print("\n6. Buyer Type Distribution:")
    print("-" * 80)
    buyer_analysis = df.groupby('Buyer_Type').agg({
        'Project_ID': 'count',
        'Ticket_Price_Cr': 'mean',
        'Booking_Status': lambda x: (x == 'Booked').sum() / len(x) * 100
    }).round(2)
    buyer_analysis.columns = ['Count', 'Avg_Ticket_Cr', 'Conversion_%']
    print(buyer_analysis)

    # 7. Possession Status Impact
    print("\n7. Possession Status Impact on Bookings:")
    print("-" * 80)
    possession_analysis = df.groupby('Possession_Status')['Booking_Status'].apply(
        lambda x: (x == 'Booked').sum() / len(x) * 100
    ).sort_values(ascending=False)
    for status, conv_rate in possession_analysis.items():
        count = len(df[df['Possession_Status'] == status])
        print(f"   {status:35s}: {conv_rate:5.2f}% conversion ({count:,} units)")

    # 8. Amenity Score Impact
    print("\n8. Amenity Score Analysis:")
    print("-" * 80)
    if df['Amenity_Score'].notna().sum() > 0:
        df_with_amenity = df[df['Amenity_Score'].notna()].copy()

        # Create amenity score bins
        df_with_amenity['Amenity_Category'] = pd.cut(
            df_with_amenity['Amenity_Score'],
            bins=[0, 60, 70, 80, 90, 100],
            labels=['Below 60', '60-70', '70-80', '80-90', '90+']
        )

        amenity_impact = df_with_amenity.groupby('Amenity_Category')['Booking_Status'].apply(
            lambda x: (x == 'Booked').sum() / len(x) * 100
        )
        print(amenity_impact)

    # 9. Quarterly Trends
    print("\n9. Quarterly Booking Trends:")
    print("-" * 80)
    quarterly_bookings = df.groupby('Purchase_Quarter')['Booking_Status'].apply(
        lambda x: (x == 'Booked').sum()
    )
    print(quarterly_bookings)

    # 10. Price Analysis
    print("\n10. Price Analysis by Configuration:")
    print("-" * 80)
    price_analysis = df.groupby('Configuration')['Ticket_Price_Cr'].agg([
        ('Min_Cr', 'min'),
        ('Max_Cr', 'max'),
        ('Mean_Cr', 'mean'),
        ('Median_Cr', 'median')
    ]).round(2)
    print(price_analysis)

def data_quality_check(df):
    """Check data quality issues"""
    print("\n" + "="*80)
    print("DATA QUALITY CHECKS")
    print("="*80)

    issues = []

    # Check for duplicates
    duplicates = df.duplicated().sum()
    print(f"\n1. Duplicate Rows: {duplicates}")
    if duplicates > 0:
        issues.append(f"Found {duplicates} duplicate rows")

    # Check for duplicate Project IDs
    duplicate_ids = df['Project_ID'].duplicated().sum()
    print(f"2. Duplicate Project IDs: {duplicate_ids}")
    if duplicate_ids > 0:
        issues.append(f"Found {duplicate_ids} duplicate Project IDs")

    # Check for negative values in numerical columns
    print(f"\n3. Checking for negative values:")
    for col in ['Ticket_Price_Cr', 'Super_Builtup_Area', 'Amenity_Score', 'Parking_Slots']:
        if col in df.columns:
            negative_count = (df[col] < 0).sum()
            print(f"   {col}: {negative_count} negative values")
            if negative_count > 0:
                issues.append(f"{col} has {negative_count} negative values")

    # Check for outliers in price
    print(f"\n4. Outlier Detection (Ticket Price):")
    Q1 = df['Ticket_Price_Cr'].quantile(0.25)
    Q3 = df['Ticket_Price_Cr'].quantile(0.75)
    IQR = Q3 - Q1
    outliers = ((df['Ticket_Price_Cr'] < (Q1 - 1.5 * IQR)) |
                (df['Ticket_Price_Cr'] > (Q3 + 1.5 * IQR))).sum()
    print(f"   Potential outliers: {outliers} ({(outliers/len(df))*100:.2f}%)")

    # Check amenity score range
    print(f"\n5. Amenity Score Range Check:")
    if df['Amenity_Score'].notna().sum() > 0:
        invalid_scores = ((df['Amenity_Score'] < 0) | (df['Amenity_Score'] > 100)).sum()
        print(f"   Invalid scores (outside 0-100): {invalid_scores}")
        if invalid_scores > 0:
            issues.append(f"Found {invalid_scores} amenity scores outside valid range")

    # Summary
    print(f"\n" + "="*80)
    if len(issues) == 0:
        print("✓ No critical data quality issues found!")
    else:
        print("⚠ Data Quality Issues Found:")
        for idx, issue in enumerate(issues, 1):
            print(f"   {idx}. {issue}")

    return issues

def save_eda_report(df, output_path):
    """Save EDA summary report"""
    print("\n" + "="*80)
    print("GENERATING EDA REPORT")
    print("="*80)

    with open(output_path, 'w') as f:
        f.write("BENGALURU LUXURY HOUSING - EDA REPORT\n")
        f.write("="*80 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

        f.write("DATASET OVERVIEW\n")
        f.write("-"*80 + "\n")
        f.write(f"Total Records: {len(df):,}\n")
        f.write(f"Total Columns: {len(df.columns)}\n")
        f.write(f"Date Range: {df['Inquiry_Date'].min()} to {df['Inquiry_Date'].max()}\n\n")

        f.write("KEY METRICS\n")
        f.write("-"*80 + "\n")
        f.write(f"Total Transaction Value: ₹{df['Ticket_Price_Cr'].sum():,.2f} Crores\n")
        f.write(f"Average Ticket Size: ₹{df['Ticket_Price_Cr'].mean():.2f} Crores\n")
        f.write(f"Booking Conversion Rate: {(len(df[df['Booking_Status']=='Booked'])/len(df)*100):.2f}%\n")
        f.write(f"Total Bookings: {len(df[df['Booking_Status']=='Booked']):,}\n\n")

        f.write("TOP PERFORMERS\n")
        f.write("-"*80 + "\n")
        f.write(f"Top Builder: {df.groupby('Builder')['Ticket_Price_Cr'].sum().idxmax()}\n")
        f.write(f"Top Micro Market: {df['Micro_Market'].value_counts().idxmax()}\n")
        f.write(f"Most Popular Configuration: {df['Configuration'].value_counts().idxmax()}\n")
        f.write(f"Best Sales Channel: {df['Sales_Channel'].value_counts().idxmax()}\n\n")

        f.write("DATA QUALITY\n")
        f.write("-"*80 + "\n")
        f.write(f"Missing Values: {df.isnull().sum().sum():,}\n")
        f.write(f"Duplicate Records: {df.duplicated().sum()}\n")
        f.write(f"Completeness: {((1 - df.isnull().sum().sum()/(len(df)*len(df.columns)))*100):.2f}%\n")

    print(f"✓ EDA report saved to: {output_path}")

def main():
    """Main EDA function"""
    print("\n" + "="*80)
    print("BENGALURU LUXURY HOUSING - EXPLORATORY DATA ANALYSIS")
    print("="*80)

    # Load data
    df = load_data('/home/user/pph_pe/data/raw/bengaluru_housing_data.csv')

    # Run analyses
    basic_info(df)
    missing_data = missing_value_analysis(df)
    numerical_analysis(df)
    categorical_analysis(df)
    business_insights(df)
    quality_issues = data_quality_check(df)

    # Save report
    save_eda_report(df, '/home/user/pph_pe/documentation/eda_report.txt')

    print("\n" + "="*80)
    print("EDA COMPLETED SUCCESSFULLY!")
    print("="*80)
    print(f"\nKey Findings:")
    print(f"1. Dataset contains {len(df):,} records across {len(df.columns)} columns")
    print(f"2. Booking conversion rate: {(len(df[df['Booking_Status']=='Booked'])/len(df)*100):.2f}%")
    print(f"3. Total market value: ₹{df['Ticket_Price_Cr'].sum():,.2f} Crores")
    print(f"4. Data quality: {((1 - df.isnull().sum().sum()/(len(df)*len(df.columns)))*100):.2f}% complete")
    print("\nNext Steps:")
    print("→ Data cleaning and preprocessing")
    print("→ Feature engineering")
    print("→ SQL database integration")

if __name__ == "__main__":
    main()
