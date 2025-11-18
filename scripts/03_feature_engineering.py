"""
Feature Engineering - Bengaluru Housing Dataset
This script creates new features to enhance the analytical capabilities
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set display options
pd.set_option('display.max_columns', None)

class FeatureEngineer:
    """Feature engineering class for Bengaluru housing dataset"""

    def __init__(self, input_path, output_path):
        self.input_path = input_path
        self.output_path = output_path
        self.df = None
        self.feature_report = []

    def load_data(self):
        """Load the cleaned dataset"""
        print("="*80)
        print("STEP 1: LOADING CLEANED DATA")
        print("="*80)
        self.df = pd.read_csv(self.input_path)
        # Convert date column back to datetime
        self.df['Inquiry_Date'] = pd.to_datetime(self.df['Inquiry_Date'])
        print(f"✓ Data loaded successfully")
        print(f"  Shape: {self.df.shape}")
        print(f"  Initial features: {len(self.df.columns)}")

    def create_price_features(self):
        """Create price-related features"""
        print("\n" + "="*80)
        print("STEP 2: CREATING PRICE FEATURES")
        print("="*80)

        # 1. Price per Square Foot
        self.df['Price_per_Sqft'] = (self.df['Ticket_Price_Cr'] * 10000000) / self.df['Super_Builtup_Area']
        self.df['Price_per_Sqft'] = self.df['Price_per_Sqft'].round(2)
        print("   ✓ Created Price_per_Sqft")

        # 2. Price Category
        price_bins = [0, 2, 4, 7, 12, float('inf')]
        price_labels = ['Economy', 'Mid-Range', 'Premium', 'Luxury', 'Ultra-Luxury']
        self.df['Price_Category'] = pd.cut(self.df['Ticket_Price_Cr'], bins=price_bins, labels=price_labels)
        print("   ✓ Created Price_Category (Economy/Mid-Range/Premium/Luxury/Ultra-Luxury)")

        # 3. Price Deviation from Market (by Micro Market and Configuration)
        market_avg = self.df.groupby(['Micro_Market', 'Configuration'])['Ticket_Price_Cr'].transform('mean')
        self.df['Price_vs_Market_Pct'] = ((self.df['Ticket_Price_Cr'] - market_avg) / market_avg * 100).round(2)
        print("   ✓ Created Price_vs_Market_Pct (% deviation from market average)")

        self.feature_report.append("Price Features: Price_per_Sqft, Price_Category, Price_vs_Market_Pct")

    def create_temporal_features(self):
        """Create time-based features"""
        print("\n" + "="*80)
        print("STEP 3: CREATING TEMPORAL FEATURES")
        print("="*80)

        # 1. Extract Year and Month from Inquiry Date
        self.df['Inquiry_Year'] = self.df['Inquiry_Date'].dt.year
        self.df['Inquiry_Month'] = self.df['Inquiry_Date'].dt.month
        self.df['Inquiry_Month_Name'] = self.df['Inquiry_Date'].dt.strftime('%B')
        print("   ✓ Created Inquiry_Year, Inquiry_Month, Inquiry_Month_Name")

        # 2. Days since inquiry
        self.df['Days_Since_Inquiry'] = (pd.Timestamp.now() - self.df['Inquiry_Date']).dt.days
        print("   ✓ Created Days_Since_Inquiry")

        # 3. Quarter Number (from Purchase_Quarter)
        quarter_mapping = {
            'Q1-FY23': 1, 'Q2-FY23': 2, 'Q3-FY23': 3, 'Q4-FY23': 4,
            'Q1-FY24': 5, 'Q2-FY24': 6, 'Q3-FY24': 7, 'Q4-FY24': 8,
            'Q1-FY25': 9, 'Q2-FY25': 10, 'Q3-FY25': 11, 'Q4-FY25': 12
        }
        self.df['Quarter_Number'] = self.df['Purchase_Quarter'].map(quarter_mapping)
        print("   ✓ Created Quarter_Number (sequential quarter identifier)")

        # 4. Financial Year
        self.df['Financial_Year'] = self.df['Purchase_Quarter'].str.extract(r'(FY\d+)')[0]
        print("   ✓ Created Financial_Year")

        self.feature_report.append("Temporal Features: Inquiry_Year, Inquiry_Month, Days_Since_Inquiry, Quarter_Number, Financial_Year")

    def create_booking_features(self):
        """Create booking-related features"""
        print("\n" + "="*80)
        print("STEP 4: CREATING BOOKING FEATURES")
        print("="*80)

        # 1. Booking Flag (binary indicator)
        self.df['Booking_Flag'] = (self.df['Booking_Status'] == 'Booked').astype(int)
        print("   ✓ Created Booking_Flag (1 for Booked, 0 for others)")

        # 2. Inquiry Stage (categorize booking status)
        stage_mapping = {
            'Inquiry': 'Early Stage',
            'Site Visit': 'Mid Stage',
            'Booked': 'Converted',
            'Cancelled': 'Lost'
        }
        self.df['Inquiry_Stage'] = self.df['Booking_Status'].map(stage_mapping)
        print("   ✓ Created Inquiry_Stage (Early/Mid/Converted/Lost)")

        # 3. Conversion Probability Score (based on various factors)
        # This is a simple heuristic score
        score = 50  # Base score

        # Add points for positive factors
        self.df['Conversion_Score'] = score

        # Amenity score contribution (0-20 points)
        self.df['Conversion_Score'] += (self.df['Amenity_Score'] / 100 * 20).round(0)

        # Ready to move properties (+15 points)
        self.df.loc[self.df['Possession_Status'] == 'Ready To Move', 'Conversion_Score'] += 15

        # Direct sales channel (+10 points)
        self.df.loc[self.df['Sales_Channel'] == 'Direct Sales', 'Conversion_Score'] += 10

        # End user buyer type (+10 points)
        self.df.loc[self.df['Buyer_Type'] == 'End User', 'Conversion_Score'] += 10

        # Normalize to 0-100
        self.df['Conversion_Score'] = self.df['Conversion_Score'].clip(0, 100)
        print("   ✓ Created Conversion_Score (0-100 probability score)")

        self.feature_report.append("Booking Features: Booking_Flag, Inquiry_Stage, Conversion_Score")

    def create_property_features(self):
        """Create property-related features"""
        print("\n" + "="*80)
        print("STEP 5: CREATING PROPERTY FEATURES")
        print("="*80)

        # 1. BHK Count (extract number from Configuration)
        self.df['BHK_Count'] = self.df['Configuration'].str.extract(r'(\d+)')[0].astype(float)
        print("   ✓ Created BHK_Count (numerical bedroom count)")

        # 2. Is Penthouse
        self.df['Is_Penthouse'] = (self.df['Configuration'] == 'Penthouse').astype(int)
        print("   ✓ Created Is_Penthouse (binary flag)")

        # 3. Property Size Category
        area_bins = [0, 1200, 1800, 2500, 4000, float('inf')]
        area_labels = ['Compact', 'Medium', 'Large', 'Very Large', 'Extra Large']
        self.df['Size_Category'] = pd.cut(self.df['Super_Builtup_Area'], bins=area_bins, labels=area_labels)
        print("   ✓ Created Size_Category (Compact/Medium/Large/Very Large/Extra Large)")

        # 4. Possession Timeline (extract months from possession status)
        def extract_timeline(status):
            if 'Ready To Move' in status:
                return 0
            elif '6 Months' in status.lower():
                return 6
            elif '1 Year' in status.lower():
                return 12
            elif '2 Years' in status.lower():
                return 24
            elif '3 Years' in status.lower():
                return 36
            else:
                return 12  # default

        self.df['Possession_Months'] = self.df['Possession_Status'].apply(extract_timeline)
        print("   ✓ Created Possession_Months (timeline in months)")

        # 5. Parking Adequacy (based on BHK)
        def parking_adequacy(row):
            bhk = row['BHK_Count']
            parking = row['Parking_Slots']
            if pd.isna(bhk):
                return 'Unknown'
            elif bhk <= 2 and parking >= 1:
                return 'Adequate'
            elif bhk <= 3 and parking >= 2:
                return 'Adequate'
            elif bhk > 3 and parking >= 2:
                return 'Adequate'
            else:
                return 'Inadequate'

        self.df['Parking_Adequacy'] = self.df.apply(parking_adequacy, axis=1)
        print("   ✓ Created Parking_Adequacy (Adequate/Inadequate)")

        self.feature_report.append("Property Features: BHK_Count, Is_Penthouse, Size_Category, Possession_Months, Parking_Adequacy")

    def create_amenity_features(self):
        """Create amenity-related features"""
        print("\n" + "="*80)
        print("STEP 6: CREATING AMENITY FEATURES")
        print("="*80)

        # 1. Amenity Category
        amenity_bins = [0, 60, 70, 80, 90, 100]
        amenity_labels = ['Basic', 'Standard', 'Good', 'Excellent', 'Premium']
        self.df['Amenity_Category'] = pd.cut(self.df['Amenity_Score'], bins=amenity_bins, labels=amenity_labels)
        print("   ✓ Created Amenity_Category (Basic/Standard/Good/Excellent/Premium)")

        # 2. Amenity vs Price Score (value for money)
        # Normalize amenity score and price to 0-1, then calculate ratio
        price_normalized = (self.df['Ticket_Price_Cr'] - self.df['Ticket_Price_Cr'].min()) / (self.df['Ticket_Price_Cr'].max() - self.df['Ticket_Price_Cr'].min())
        amenity_normalized = self.df['Amenity_Score'] / 100

        # Higher amenity relative to price = better value
        self.df['Amenity_Value_Score'] = (amenity_normalized / (price_normalized + 0.1) * 50).clip(0, 100).round(0)
        print("   ✓ Created Amenity_Value_Score (value for money metric)")

        self.feature_report.append("Amenity Features: Amenity_Category, Amenity_Value_Score")

    def create_location_features(self):
        """Create location-related features"""
        print("\n" + "="*80)
        print("STEP 7: CREATING LOCATION FEATURES")
        print("="*80)

        # 1. Market Popularity (based on project count in micro market)
        market_counts = self.df['Micro_Market'].value_counts()
        self.df['Market_Popularity_Score'] = self.df['Micro_Market'].map(market_counts)
        print("   ✓ Created Market_Popularity_Score (number of projects in area)")

        # 2. Market Price Level (relative to overall average)
        market_avg_price = self.df.groupby('Micro_Market')['Ticket_Price_Cr'].transform('mean')
        overall_avg = self.df['Ticket_Price_Cr'].mean()

        self.df['Market_Price_Level'] = pd.cut(
            market_avg_price,
            bins=[0, overall_avg * 0.8, overall_avg * 1.2, float('inf')],
            labels=['Affordable', 'Moderate', 'Premium']
        )
        print("   ✓ Created Market_Price_Level (Affordable/Moderate/Premium)")

        # 3. Builder Market Presence (projects by builder in market)
        builder_market = self.df.groupby(['Builder', 'Micro_Market']).size().reset_index(name='Builder_Market_Count')
        self.df = self.df.merge(builder_market, on=['Builder', 'Micro_Market'], how='left')
        print("   ✓ Created Builder_Market_Count (builder's projects in this market)")

        self.feature_report.append("Location Features: Market_Popularity_Score, Market_Price_Level, Builder_Market_Count")

    def create_builder_features(self):
        """Create builder-related features"""
        print("\n" + "="*80)
        print("STEP 8: CREATING BUILDER FEATURES")
        print("="*80)

        # 1. Builder Booking Rate
        builder_stats = self.df.groupby('Builder').agg({
            'Booking_Flag': ['sum', 'count']
        })
        builder_stats.columns = ['Bookings', 'Total']
        builder_stats['Booking_Rate'] = (builder_stats['Bookings'] / builder_stats['Total'] * 100).round(2)

        self.df = self.df.merge(
            builder_stats[['Booking_Rate']],
            left_on='Builder',
            right_index=True,
            how='left'
        )
        self.df.rename(columns={'Booking_Rate': 'Builder_Booking_Rate'}, inplace=True)
        print("   ✓ Created Builder_Booking_Rate (% of bookings for builder)")

        # 2. Builder Premium Score (based on average price)
        builder_avg_price = self.df.groupby('Builder')['Ticket_Price_Cr'].transform('mean')
        overall_avg = self.df['Ticket_Price_Cr'].mean()
        self.df['Builder_Premium_Score'] = ((builder_avg_price / overall_avg) * 100).round(0)
        print("   ✓ Created Builder_Premium_Score (price premium vs market)")

        # 3. Builder Size Category
        builder_counts = self.df['Builder'].value_counts()
        self.df['Builder_Project_Count'] = self.df['Builder'].map(builder_counts)

        self.df['Builder_Size'] = pd.cut(
            self.df['Builder_Project_Count'],
            bins=[0, 3000, 6000, float('inf')],
            labels=['Small', 'Medium', 'Large']
        )
        print("   ✓ Created Builder_Size (Small/Medium/Large)")

        self.feature_report.append("Builder Features: Builder_Booking_Rate, Builder_Premium_Score, Builder_Size")

    def create_interaction_features(self):
        """Create interaction features"""
        print("\n" + "="*80)
        print("STEP 9: CREATING INTERACTION FEATURES")
        print("="*80)

        # 1. Premium Property Flag
        self.df['Is_Premium_Property'] = (
            ((self.df['Ticket_Price_Cr'] > 7) |
             (self.df['Amenity_Score'] > 85) |
             (self.df['Is_Penthouse'] == 1))
        ).astype(int)
        print("   ✓ Created Is_Premium_Property (based on price, amenities, or penthouse)")

        # 2. Investment Attractiveness Score
        # Combine multiple factors
        investment_score = (
            (self.df['Builder_Booking_Rate'] / 100 * 30) +  # Builder reputation
            (self.df['Amenity_Score'] / 100 * 25) +  # Amenities
            ((100 - abs(self.df['Price_vs_Market_Pct'])) / 100 * 20) +  # Price competitiveness
            ((self.df['Possession_Months'] == 0).astype(int) * 25)  # Ready to move
        )
        self.df['Investment_Attractiveness'] = investment_score.clip(0, 100).round(0)
        print("   ✓ Created Investment_Attractiveness (composite score 0-100)")

        # 3. High Value Deal Flag
        self.df['High_Value_Deal'] = (
            (self.df['Ticket_Price_Cr'] > self.df['Ticket_Price_Cr'].quantile(0.75)) &
            (self.df['Amenity_Value_Score'] > 50)
        ).astype(int)
        print("   ✓ Created High_Value_Deal (high price + good value)")

        self.feature_report.append("Interaction Features: Is_Premium_Property, Investment_Attractiveness, High_Value_Deal")

    def create_text_features(self):
        """Create features from text comments"""
        print("\n" + "="*80)
        print("STEP 10: CREATING TEXT FEATURES")
        print("="*80)

        # 1. Comment Sentiment (simple keyword-based)
        positive_keywords = ['excellent', 'good', 'great', 'loved', 'premium', 'perfect', 'top']
        negative_keywords = ['high', 'need', 'waiting', 'concerned', 'pending', 'uncertain']

        def simple_sentiment(comment):
            if pd.isna(comment) or comment == 'No comments provided':
                return 'Neutral'
            comment_lower = comment.lower()
            has_positive = any(kw in comment_lower for kw in positive_keywords)
            has_negative = any(kw in comment_lower for kw in negative_keywords)

            if has_positive and not has_negative:
                return 'Positive'
            elif has_negative and not has_positive:
                return 'Negative'
            else:
                return 'Neutral'

        self.df['Comment_Sentiment'] = self.df['Buyer_Comments'].apply(simple_sentiment)
        print("   ✓ Created Comment_Sentiment (Positive/Negative/Neutral)")

        # 2. Has Comments Flag
        self.df['Has_Comments'] = (~self.df['Buyer_Comments'].isin(['No comments provided', ''])).astype(int)
        print("   ✓ Created Has_Comments (binary flag)")

        self.feature_report.append("Text Features: Comment_Sentiment, Has_Comments")

    def save_engineered_data(self):
        """Save the feature-engineered dataset"""
        print("\n" + "="*80)
        print("STEP 11: SAVING FEATURE-ENGINEERED DATA")
        print("="*80)

        # Reorder columns for better organization
        id_cols = ['Project_ID']
        location_cols = ['Micro_Market', 'Market_Popularity_Score', 'Market_Price_Level']
        builder_cols = ['Builder', 'Builder_Booking_Rate', 'Builder_Premium_Score',
                       'Builder_Size', 'Builder_Project_Count', 'Builder_Market_Count']
        property_cols = ['Configuration', 'BHK_Count', 'Is_Penthouse', 'Super_Builtup_Area',
                        'Size_Category', 'Parking_Slots', 'Parking_Adequacy',
                        'Floor_Preference', 'Facing']
        price_cols = ['Ticket_Price_Cr', 'Price_per_Sqft', 'Price_Category',
                     'Price_vs_Market_Pct']
        amenity_cols = ['Amenity_Score', 'Amenity_Category', 'Amenity_Value_Score']
        possession_cols = ['Possession_Status', 'Possession_Months']
        booking_cols = ['Booking_Status', 'Booking_Flag', 'Inquiry_Stage', 'Conversion_Score']
        temporal_cols = ['Purchase_Quarter', 'Quarter_Number', 'Financial_Year',
                        'Inquiry_Date', 'Inquiry_Year', 'Inquiry_Month',
                        'Inquiry_Month_Name', 'Days_Since_Inquiry']
        channel_cols = ['Sales_Channel', 'Buyer_Type']
        comment_cols = ['Buyer_Comments', 'Comment_Sentiment', 'Has_Comments']
        score_cols = ['Is_Premium_Property', 'Investment_Attractiveness', 'High_Value_Deal']

        # Combine all columns
        ordered_cols = (id_cols + location_cols + builder_cols + property_cols +
                       price_cols + amenity_cols + possession_cols + booking_cols +
                       temporal_cols + channel_cols + comment_cols + score_cols)

        # Reorder
        self.df = self.df[ordered_cols]

        # Save to CSV
        self.df.to_csv(self.output_path, index=False)
        print(f"✓ Feature-engineered data saved to: {self.output_path}")
        print(f"  Final shape: {self.df.shape}")
        print(f"  Total features: {len(self.df.columns)}")
        print(f"  New features created: {len(self.df.columns) - 17}")

        # Save feature engineering report
        report_path = '/home/user/pph_pe/documentation/feature_engineering_report.txt'
        with open(report_path, 'w') as f:
            f.write("FEATURE ENGINEERING REPORT\n")
            f.write("="*80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("FEATURES CREATED:\n")
            f.write("-"*80 + "\n")
            for idx, feature_group in enumerate(self.feature_report, 1):
                f.write(f"{idx}. {feature_group}\n")
            f.write("\n" + "="*80 + "\n")
            f.write(f"Original features: 17\n")
            f.write(f"New features: {len(self.df.columns) - 17}\n")
            f.write(f"Total features: {len(self.df.columns)}\n")
            f.write("\nALL FEATURES:\n")
            f.write("-"*80 + "\n")
            for idx, col in enumerate(self.df.columns, 1):
                f.write(f"{idx:2d}. {col}\n")

        print(f"✓ Feature engineering report saved to: {report_path}")

    def run_feature_engineering_pipeline(self):
        """Run the complete feature engineering pipeline"""
        print("\n" + "="*80)
        print("BENGALURU HOUSING - FEATURE ENGINEERING PIPELINE")
        print("="*80)

        start_time = datetime.now()

        # Execute feature engineering steps
        self.load_data()
        self.create_price_features()
        self.create_temporal_features()
        self.create_booking_features()
        self.create_property_features()
        self.create_amenity_features()
        self.create_location_features()
        self.create_builder_features()
        self.create_interaction_features()
        self.create_text_features()
        self.save_engineered_data()

        # Summary
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        print("\n" + "="*80)
        print("FEATURE ENGINEERING COMPLETED SUCCESSFULLY!")
        print("="*80)
        print(f"Time taken: {duration:.2f} seconds")
        print(f"Records processed: {len(self.df):,}")
        print(f"Features created: {len(self.df.columns) - 17}")
        print(f"Total features: {len(self.df.columns)}")
        print("\nNext Steps:")
        print("→ SQL database schema creation")
        print("→ Data loading to SQL")

def main():
    """Main function"""
    input_path = '/home/user/pph_pe/data/cleaned/bengaluru_housing_cleaned.csv'
    output_path = '/home/user/pph_pe/data/cleaned/bengaluru_housing_final.csv'

    engineer = FeatureEngineer(input_path, output_path)
    engineer.run_feature_engineering_pipeline()

if __name__ == "__main__":
    main()
