"""
Generate Sample Bengaluru Housing Dataset
This script creates a realistic dataset matching the project requirements
with 100,000+ records for luxury housing in Bengaluru
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Configuration
NUM_RECORDS = 100000

# Define realistic data distributions
MICRO_MARKETS = [
    'Whitefield', 'Electronic City', 'Sarjapur Road', 'Hennur Road',
    'Marathahalli', 'Bellandur', 'HSR Layout', 'Koramangala',
    'Indiranagar', 'JP Nagar', 'Bannerghatta Road', 'Kanakapura Road',
    'Yeshwanthpur', 'Hebbal', 'Yelahanka', 'Devanahalli',
    'Thanisandra', 'Varthur', 'Hoodi', 'KR Puram'
]

BUILDERS = [
    'Prestige Group', 'Brigade Group', 'Sobha Developers', 'Godrej Properties',
    'Puravankara', 'Total Environment', 'Mahindra Lifespaces', 'Shriram Properties',
    'Salarpuria Sattva', 'Shapoorji Pallonji', 'Mantri Developers', 'RMZ Corp',
    'Embassy Group', 'Assetz Property', 'Provident Housing', 'Nitesh Estates',
    'Concorde Group', 'Adarsh Developers', 'Ozone Group', 'Aparna Constructions'
]

CONFIGURATIONS = [
    '2BHK', '2.5BHK', '3BHK', '3.5BHK', '4BHK', '4.5BHK', '5BHK', 'Penthouse'
]

POSSESSION_STATUS = [
    'Ready to Move', 'Under Construction - 6 months', 'Under Construction - 1 year',
    'Under Construction - 2 years', 'Under Construction - 3 years'
]

BOOKING_STATUS = ['Booked', 'Inquiry', 'Site Visit', 'Cancelled']

SALES_CHANNELS = [
    'Direct Sales', 'Channel Partner', 'Online Portal', 'Reference',
    'Property Exhibition', 'Digital Marketing'
]

BUYER_TYPES = ['End User', 'Investor', 'NRI', 'Corporate']

COMMENTS_POSITIVE = [
    'Excellent amenities and location',
    'Good connectivity and infrastructure',
    'Premium quality construction',
    'Great investment opportunity',
    'Loved the spacious layout',
    'Very well planned community',
    'Top notch amenities',
    'Perfect for family living',
    'Good appreciation potential',
    'Trusted builder reputation'
]

COMMENTS_NEGATIVE = [
    'Price seems high for the area',
    'Need better amenities',
    'Possession timeline uncertain',
    'Traffic congestion in area',
    'Looking for better deals',
    'Waiting for price correction',
    'Concerned about construction quality',
    'Need more payment flexibility',
    'Area development pending',
    'Comparing with other projects'
]

COMMENTS_NEUTRAL = [
    'Need to think about it',
    'Will discuss with family',
    'Exploring options',
    'Considering budget',
    'Waiting for bank approval',
    'Need legal verification',
    'Comparing different properties',
    'Will visit again',
    'Need to check documentation',
    'Evaluating investment'
]

def generate_dataset():
    """Generate realistic Bengaluru housing dataset"""

    print(f"Generating {NUM_RECORDS:,} records...")

    data = []

    for i in range(NUM_RECORDS):
        # Basic identifiers
        project_id = f"PRJ{str(i+1000).zfill(6)}"
        micro_market = np.random.choice(MICRO_MARKETS)
        builder = np.random.choice(BUILDERS)

        # Configuration based distribution (more 2BHK/3BHK, less penthouses)
        config_weights = [0.25, 0.15, 0.30, 0.10, 0.12, 0.05, 0.02, 0.01]
        configuration = np.random.choice(CONFIGURATIONS, p=config_weights)

        # Pricing based on configuration
        base_prices = {
            '2BHK': (1.5, 3.0),
            '2.5BHK': (2.0, 3.5),
            '3BHK': (2.5, 5.0),
            '3.5BHK': (3.5, 6.0),
            '4BHK': (4.5, 8.0),
            '4.5BHK': (6.0, 10.0),
            '5BHK': (8.0, 15.0),
            'Penthouse': (12.0, 30.0)
        }

        price_range = base_prices[configuration]
        ticket_price_cr = round(np.random.uniform(price_range[0], price_range[1]), 2)

        # Super built-up area based on configuration
        area_ranges = {
            '2BHK': (1000, 1400),
            '2.5BHK': (1200, 1600),
            '3BHK': (1400, 2000),
            '3.5BHK': (1800, 2400),
            '4BHK': (2200, 3000),
            '4.5BHK': (2800, 3500),
            '5BHK': (3200, 4500),
            'Penthouse': (4000, 8000)
        }

        area_range = area_ranges[configuration]
        super_builtup_area = np.random.randint(area_range[0], area_range[1])

        # Possession status
        possession_status = np.random.choice(POSSESSION_STATUS, p=[0.15, 0.25, 0.30, 0.20, 0.10])

        # Amenity score (higher for premium builders)
        premium_builders = ['Prestige Group', 'Brigade Group', 'Sobha Developers',
                           'Godrej Properties', 'Total Environment']
        if builder in premium_builders:
            amenity_score = np.random.randint(75, 96)
        else:
            amenity_score = np.random.randint(60, 85)

        # Add some missing amenity scores (5% null)
        if np.random.random() < 0.05:
            amenity_score = None

        # Booking status (higher booking rate for ready-to-move and premium builders)
        if possession_status == 'Ready to Move' or builder in premium_builders:
            booking_weights = [0.50, 0.25, 0.15, 0.10]
        else:
            booking_weights = [0.35, 0.30, 0.20, 0.15]

        booking_status = np.random.choice(BOOKING_STATUS, p=booking_weights)

        # Purchase quarter (FY2023-FY2025)
        quarters = ['Q1-FY23', 'Q2-FY23', 'Q3-FY23', 'Q4-FY23',
                   'Q1-FY24', 'Q2-FY24', 'Q3-FY24', 'Q4-FY24',
                   'Q1-FY25', 'Q2-FY25']
        purchase_quarter = np.random.choice(quarters)

        # Sales channel
        sales_channel = np.random.choice(SALES_CHANNELS, p=[0.30, 0.35, 0.15, 0.10, 0.05, 0.05])

        # Buyer type
        buyer_type = np.random.choice(BUYER_TYPES, p=[0.50, 0.30, 0.15, 0.05])

        # Buyer comments based on booking status
        if booking_status == 'Booked':
            buyer_comments = np.random.choice(COMMENTS_POSITIVE)
        elif booking_status == 'Cancelled':
            buyer_comments = np.random.choice(COMMENTS_NEGATIVE)
        else:
            buyer_comments = np.random.choice(COMMENTS_NEUTRAL)

        # Add some missing comments (3% null)
        if np.random.random() < 0.03:
            buyer_comments = None

        # Inquiry date (within last 2 years)
        days_ago = np.random.randint(0, 730)
        inquiry_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')

        # Floor preference
        floor_preference = np.random.choice(['Low Floor', 'Mid Floor', 'High Floor', 'Penthouse Floor'],
                                           p=[0.20, 0.40, 0.35, 0.05])

        # Parking slots
        if configuration in ['2BHK', '2.5BHK']:
            parking_slots = np.random.choice([1, 2], p=[0.7, 0.3])
        elif configuration in ['3BHK', '3.5BHK']:
            parking_slots = np.random.choice([1, 2, 3], p=[0.3, 0.6, 0.1])
        else:
            parking_slots = np.random.choice([2, 3, 4], p=[0.4, 0.5, 0.1])

        # Facing
        facing = np.random.choice(['North', 'South', 'East', 'West',
                                  'North-East', 'North-West', 'South-East', 'South-West'])

        # Create record
        record = {
            'Project_ID': project_id,
            'Micro_Market': micro_market,
            'Builder': builder,
            'Configuration': configuration,
            'Ticket_Price_Cr': ticket_price_cr,
            'Super_Builtup_Area': super_builtup_area,
            'Possession_Status': possession_status,
            'Amenity_Score': amenity_score,
            'Booking_Status': booking_status,
            'Purchase_Quarter': purchase_quarter,
            'Sales_Channel': sales_channel,
            'Buyer_Type': buyer_type,
            'Buyer_Comments': buyer_comments,
            'Inquiry_Date': inquiry_date,
            'Floor_Preference': floor_preference,
            'Parking_Slots': parking_slots,
            'Facing': facing
        }

        data.append(record)

        # Progress indicator
        if (i + 1) % 10000 == 0:
            print(f"Generated {i+1:,} records...")

    # Create DataFrame
    df = pd.DataFrame(data)

    return df

if __name__ == "__main__":
    print("=" * 60)
    print("Bengaluru Luxury Housing Dataset Generator")
    print("=" * 60)

    # Generate dataset
    df = generate_dataset()

    # Save to CSV
    output_path = '/home/user/pph_pe/data/raw/bengaluru_housing_data.csv'
    df.to_csv(output_path, index=False)

    print("\n" + "=" * 60)
    print(f"Dataset generated successfully!")
    print(f"Total records: {len(df):,}")
    print(f"File saved to: {output_path}")
    print("=" * 60)

    # Display basic info
    print("\nDataset Info:")
    print(f"Shape: {df.shape}")
    print(f"\nColumns: {list(df.columns)}")
    print(f"\nFirst few records:")
    print(df.head())
    print(f"\nData types:")
    print(df.dtypes)
    print(f"\nMissing values:")
    print(df.isnull().sum())
