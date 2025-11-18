# Luxury Housing Sales Analysis – Bengaluru

## Project Overview
This project builds a complete real estate analytics solution using Python for data cleaning, SQL for data warehousing, and Power BI for interactive dashboards. The analysis uses a complex housing dataset with 100,000+ records from Bengaluru's luxury real estate market.

## Project Structure
```
pph_pe/
├── data/
│   ├── raw/                    # Raw dataset from source
│   └── cleaned/                # Cleaned and processed data
├── scripts/
│   ├── 01_eda.py              # Exploratory Data Analysis
│   ├── 02_data_cleaning.py    # Data cleaning and preprocessing
│   ├── 03_feature_engineering.py  # Feature creation
│   └── 04_sql_loader.py       # Load data to SQL database
├── sql_scripts/
│   ├── schema.sql             # Database schema creation
│   └── queries.sql            # Validation and analysis queries
├── powerbi_files/
│   └── dashboard_guide.md     # Power BI setup and DAX measures
├── documentation/
│   └── insights.md            # Business insights and findings
└── README.md
```

## Tech Stack
- **Python**: Pandas, NumPy, SQLAlchemy, PyMySQL
- **SQL**: MySQL/PostgreSQL
- **Power BI**: Dashboard and visualization
- **Git**: Version control

## Dataset
- **Size**: 100,000+ rows
- **Key Columns**: Project_ID, Micro_Market, Builder, Ticket_Price_Cr, Configuration, Possession_Status, Amenity_Score, Booking_Status, Purchase_Quarter, Sales_Channel, Buyer_Type, Buyer_Comments

## Pipeline Steps

### Step 1: Python - Data Cleaning & Feature Engineering
- Load raw CSV file
- Handle missing values and inconsistent formats
- Normalize text fields (Builder, Micro_Market)
- Derive new columns: Price_per_Sqft, Quarter_Number, Booking_Flag
- Output cleaned data

### Step 2: SQL - Data Warehousing
- Create database schema
- Load cleaned data using Python
- Run validation queries

### Step 3: Power BI - Dashboard Creation
- Connect to SQL database
- Build interactive visualizations
- Create KPIs and DAX measures

## Business Use Cases
1. **Market Intelligence**: Identify high-performing localities and builder trends
2. **Sales Optimization**: Analyze booking and inquiry patterns
3. **Buyer Persona Building**: Segment buyers based on type and sentiment
4. **Competitive Pricing**: Compare pricing strategies across builders
5. **Amenity Impact**: Correlate amenities with booking rates
6. **Quarterly Trends**: Track market patterns for investment decisions

## Power BI Visualizations
1. Market trends (quarter-over-quarter)
2. Builder performance analysis
3. Amenity score vs booking conversion
4. Micro-market booking rates
5. Configuration demand analysis
6. Sales channel efficiency
7. Quarterly builder contribution
8. Possession status impact
9. Geographic distribution
10. Top performer KPIs

## Installation & Setup

### Prerequisites
```bash
pip install pandas numpy sqlalchemy pymysql python-dotenv openpyxl
```

### Database Setup
1. Install MySQL or PostgreSQL
2. Create database: `CREATE DATABASE bengaluru_housing;`
3. Configure connection in `.env` file

### Running the Pipeline
```bash
# Step 1: EDA
python scripts/01_eda.py

# Step 2: Data Cleaning
python scripts/02_data_cleaning.py

# Step 3: Feature Engineering
python scripts/03_feature_engineering.py

# Step 4: Load to SQL
python scripts/04_sql_loader.py
```

## Author
Project developed as part of real estate market analytics initiative

## License
MIT License
