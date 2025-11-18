# Power BI Setup Guide - Bengaluru Housing Analytics

## Table of Contents
1. [Database Connection Setup](#database-connection-setup)
2. [Data Model Configuration](#data-model-configuration)
3. [DAX Measures](#dax-measures)
4. [Dashboard Visualizations](#dashboard-visualizations)
5. [Best Practices](#best-practices)

---

## 1. Database Connection Setup

### Option A: SQLite Connection (Demo)

1. **Open Power BI Desktop**
2. **Get Data** → **More** → **Database** → **SQLite Database**
3. **Database Path**: `/home/user/pph_pe/data/bengaluru_housing.db`
4. **Select Tables**:
   - `housing_data` (main table)
   - `builder_summary`
   - `market_summary`
   - `configuration_summary`
5. **Click Load**

### Option B: MySQL Connection (Production)

1. **Open Power BI Desktop**
2. **Get Data** → **More** → **Database** → **MySQL Database**
3. **Server**: `localhost` or your server address
4. **Database**: `bengaluru_housing`
5. **Credentials**:
   - Username: `your_username`
   - Password: `your_password`
6. **Data Connectivity Mode**:
   - **Import** (recommended for this dataset size)
   - **DirectQuery** (for real-time updates)
7. **Select Tables**:
   - `housing_data`
   - `builder_summary`
   - `market_summary`
   - `configuration_summary`
8. **Click Load**

### Option C: PostgreSQL Connection

1. **Get Data** → **PostgreSQL Database**
2. **Server**: `localhost:5432`
3. **Database**: `bengaluru_housing`
4. Follow similar steps as MySQL

---

## 2. Data Model Configuration

### Relationships

Most likely you won't need explicit relationships since we're using a single main table (`housing_data`) with pre-joined summary tables. However, if needed:

```
housing_data[builder] → builder_summary[builder] (Many-to-One)
housing_data[micro_market] → market_summary[micro_market] (Many-to-One)
housing_data[configuration] → configuration_summary[configuration] (Many-to-One)
```

### Data Types Verification

Ensure correct data types in Power Query:
- `ticket_price_cr`: Decimal Number
- `inquiry_date`: Date
- `booking_flag`: Whole Number (0/1)
- `amenity_score`: Whole Number
- Text fields: Text
- All score/rate fields: Decimal Number

---

## 3. DAX Measures

### Basic Metrics

```dax
// Total Projects
Total Projects = COUNTROWS(housing_data)

// Total Bookings
Total Bookings = SUM(housing_data[booking_flag])

// Total Inquiries (non-booked)
Total Inquiries = [Total Projects] - [Total Bookings]

// Total Sales Value
Total Sales (Cr) = SUM(housing_data[ticket_price_cr])

// Average Ticket Price
Avg Ticket Price (Cr) = AVERAGE(housing_data[ticket_price_cr])

// Median Ticket Price
Median Ticket Price (Cr) = MEDIAN(housing_data[ticket_price_cr])
```

### Conversion Metrics

```dax
// Booking Conversion Rate
Booking Conversion Rate =
DIVIDE(
    [Total Bookings],
    [Total Projects],
    0
) * 100

// Booking Conversion Rate (Formatted)
Booking Conversion % =
FORMAT(
    DIVIDE([Total Bookings], [Total Projects], 0),
    "0.00%"
)

// Conversion Status
Conversion Status =
VAR ConvRate = [Booking Conversion Rate]
RETURN
    SWITCH(
        TRUE(),
        ConvRate >= 50, "Excellent",
        ConvRate >= 40, "Good",
        ConvRate >= 30, "Average",
        "Poor"
    )
```

### Time Intelligence

```dax
// Total Sales YTD
Sales YTD (Cr) =
TOTALYTD(
    [Total Sales (Cr)],
    housing_data[inquiry_date]
)

// Previous Quarter Sales
Sales PQ (Cr) =
CALCULATE(
    [Total Sales (Cr)],
    DATEADD(housing_data[inquiry_date], -1, QUARTER)
)

// Quarter over Quarter Growth
QoQ Growth % =
VAR CurrentQ = [Total Sales (Cr)]
VAR PreviousQ = [Sales PQ (Cr)]
RETURN
    DIVIDE(CurrentQ - PreviousQ, PreviousQ, 0) * 100

// Moving Average (3 Quarters)
Sales MA3Q (Cr) =
AVERAGEX(
    DATESINPERIOD(
        housing_data[inquiry_date],
        LASTDATE(housing_data[inquiry_date]),
        -3,
        QUARTER
    ),
    [Total Sales (Cr)]
)
```

### Segmentation Metrics

```dax
// Premium Properties Count
Premium Properties =
CALCULATE(
    [Total Projects],
    housing_data[is_premium_property] = 1
)

// Premium Properties %
Premium % =
DIVIDE(
    [Premium Properties],
    [Total Projects],
    0
) * 100

// High Value Deals
High Value Deals =
CALCULATE(
    [Total Projects],
    housing_data[high_value_deal] = 1
)

// Average Amenity Score
Avg Amenity Score =
AVERAGE(housing_data[amenity_score])

// Properties by Price Category
Properties by Price Category =
CALCULATE(
    [Total Projects],
    ALLEXCEPT(housing_data, housing_data[price_category])
)
```

### Builder Performance

```dax
// Builder Market Share
Builder Market Share % =
VAR BuilderSales = [Total Sales (Cr)]
VAR TotalMarketSales =
    CALCULATE(
        [Total Sales (Cr)],
        ALL(housing_data[builder])
    )
RETURN
    DIVIDE(BuilderSales, TotalMarketSales, 0) * 100

// Builder Booking Success Rate
Builder Success Rate =
VAR BuilderBookings = [Total Bookings]
VAR BuilderTotal = [Total Projects]
RETURN
    DIVIDE(BuilderBookings, BuilderTotal, 0) * 100

// Top Builder Indicator
Is Top Builder =
VAR CurrentBuilderSales = [Total Sales (Cr)]
VAR TopBuilderSales =
    MAXX(
        ALL(housing_data[builder]),
        [Total Sales (Cr)]
    )
RETURN
    IF(CurrentBuilderSales = TopBuilderSales, "⭐ Top Builder", "")
```

### Location Analysis

```dax
// Market Popularity
Market Activity =
CALCULATE(
    [Total Projects],
    ALLEXCEPT(housing_data, housing_data[micro_market])
)

// Average Market Price
Avg Market Price (Cr) =
CALCULATE(
    AVERAGE(housing_data[ticket_price_cr]),
    ALLEXCEPT(housing_data, housing_data[micro_market])
)

// Market vs Overall Price Variance
Market Price Variance % =
VAR MarketAvg = [Avg Market Price (Cr)]
VAR OverallAvg =
    CALCULATE(
        AVERAGE(housing_data[ticket_price_cr]),
        ALL(housing_data)
    )
RETURN
    DIVIDE(MarketAvg - OverallAvg, OverallAvg, 0) * 100
```

### Composite Scores

```dax
// Investment Score
Avg Investment Score =
AVERAGE(housing_data[investment_attractiveness])

// High Investment Opportunities
High Investment Count =
CALCULATE(
    [Total Projects],
    housing_data[investment_attractiveness] >= 70
)

// Conversion Probability
Avg Conversion Probability =
AVERAGE(housing_data[conversion_score])

// Value Score
Avg Value Score =
AVERAGE(housing_data[amenity_value_score])
```

### Advanced Calculations

```dax
// Price per Sqft Benchmark
Price per Sqft vs Benchmark =
VAR CurrentPriceSqft = AVERAGE(housing_data[price_per_sqft])
VAR BenchmarkPrice =
    CALCULATE(
        AVERAGE(housing_data[price_per_sqft]),
        ALL(housing_data)
    )
RETURN
    CurrentPriceSqft - BenchmarkPrice

// Sentiment Analysis
Positive Sentiment % =
DIVIDE(
    CALCULATE(
        [Total Projects],
        housing_data[comment_sentiment] = "Positive"
    ),
    CALCULATE(
        [Total Projects],
        housing_data[has_comments] = 1
    ),
    0
) * 100

// Ready to Move %
Ready to Move % =
DIVIDE(
    CALCULATE(
        [Total Projects],
        housing_data[possession_months] = 0
    ),
    [Total Projects],
    0
) * 100

// Average Days to Decision
Avg Days to Decision =
CALCULATE(
    AVERAGE(housing_data[days_since_inquiry]),
    housing_data[booking_flag] = 1
)
```

### Calculated Columns (Add in Power Query or as Calculated Columns)

```dax
// Price Tier
Price Tier =
SWITCH(
    TRUE(),
    housing_data[ticket_price_cr] < 3, "Budget",
    housing_data[ticket_price_cr] < 6, "Mid-Range",
    housing_data[ticket_price_cr] < 10, "Premium",
    "Luxury"
)

// Booking Status Icon
Booking Icon =
SWITCH(
    housing_data[booking_status],
    "Booked", "✓",
    "Cancelled", "✗",
    "Site Visit", "→",
    "○"
)

// Quarter Label
Quarter Label =
"Q" & housing_data[quarter_number]

// Performance Rating
Performance Rating =
VAR Score = housing_data[investment_attractiveness]
RETURN
    SWITCH(
        TRUE(),
        Score >= 80, "⭐⭐⭐⭐⭐",
        Score >= 70, "⭐⭐⭐⭐",
        Score >= 60, "⭐⭐⭐",
        Score >= 50, "⭐⭐",
        "⭐"
    )
```

---

## 4. Dashboard Visualizations

### Page 1: Executive Overview

**KPI Cards:**
- Total Projects
- Total Bookings
- Booking Conversion Rate
- Total Sales Value (Cr)
- Average Ticket Price

**Charts:**
1. **Line Chart**: Quarterly Booking Trends
   - X-axis: `purchase_quarter`
   - Y-axis: `Total Bookings`
   - Legend: `financial_year`

2. **Stacked Bar Chart**: Top 10 Builders by Sales
   - Y-axis: `builder` (top 10)
   - X-axis: `Total Sales (Cr)`
   - Legend: `booking_status`

3. **Map**: Geographic Distribution
   - Location: `micro_market`
   - Size: `Total Projects`
   - Color: `Booking Conversion Rate`

4. **Donut Chart**: Configuration Mix
   - Legend: `configuration`
   - Values: `Total Projects`

**Slicers:**
- Financial Year
- Micro Market
- Builder
- Price Category

---

### Page 2: Market Intelligence

**Visuals:**

1. **Matrix**: Market Performance
   - Rows: `micro_market`
   - Values:
     - `Total Projects`
     - `Total Sales (Cr)`
     - `Booking Conversion Rate`
     - `Avg Amenity Score`

2. **Scatter Plot**: Amenity vs Conversion
   - X-axis: `amenity_score`
   - Y-axis: `Booking Conversion Rate`
   - Size: `Total Projects`
   - Color: `price_category`

3. **Clustered Column**: Market Price Levels
   - X-axis: `micro_market`
   - Y-axis: `Avg Ticket Price (Cr)`
   - Legend: `market_price_level`

4. **Table**: Top Markets Detail
   - Columns: Market, Projects, Sales, Conversion %, Avg Price

**Filters:**
- Possession Status
- Configuration
- Builder Size

---

### Page 3: Builder Analysis

**Visuals:**

1. **Stacked Bar**: Builder Performance
   - Y-axis: `builder`
   - X-axis: `Total Projects`
   - Legend: `booking_status`

2. **Line and Clustered Column**: Builder Trends
   - X-axis: `purchase_quarter`
   - Column: `Total Projects`
   - Line: `Builder Success Rate`

3. **Heat Map**: Builder x Market Matrix
   - Rows: `builder`
   - Columns: `micro_market`
   - Values: `Total Sales (Cr)`

4. **Card Grid**: Builder KPIs
   - Top Builder
   - Highest Conversion Rate
   - Most Projects
   - Premium Leader

---

### Page 4: Booking Conversion Analysis

**Visuals:**

1. **Funnel Chart**: Sales Funnel
   - Stages: Inquiry → Site Visit → Booked
   - Values: Count

2. **100% Stacked Column**: Conversion by Channel
   - X-axis: `sales_channel`
   - Y-axis: `% of Total`
   - Legend: `booking_status`

3. **Column Chart**: Conversion Factors
   - X-axis: Various factors (Amenity Category, Possession Status, etc.)
   - Y-axis: `Booking Conversion Rate`

4. **Scatter**: Price vs Conversion
   - X-axis: `ticket_price_cr`
   - Y-axis: `conversion_score`
   - Color: `booking_status`

---

### Page 5: Configuration & Pricing

**Visuals:**

1. **Table**: Configuration Analysis
   - Configuration
   - Total Units
   - Avg Price (Cr)
   - Avg Price/Sqft
   - Booking Rate

2. **Box and Whisker**: Price Distribution
   - Category: `configuration`
   - Values: `ticket_price_cr`

3. **Waterfall**: Price Breakdown
   - Category: `price_category`
   - Values: `Total Sales (Cr)`

4. **Gauge**: Price vs Market
   - Value: `Market Price Variance %`
   - Target: 0

---

### Page 6: Quarterly Trends

**Visuals:**

1. **Line Chart**: Sales Trends
   - X-axis: `purchase_quarter`
   - Y-axis: `Total Sales (Cr)`
   - Secondary Y-axis: `Booking Conversion Rate`

2. **Column Chart**: QoQ Growth
   - X-axis: `purchase_quarter`
   - Y-axis: `QoQ Growth %`

3. **Area Chart**: Cumulative Sales
   - X-axis: `purchase_quarter`
   - Y-axis: `Sales YTD (Cr)`

4. **Table**: Quarterly Summary
   - Quarter
   - Inquiries
   - Bookings
   - Conversion %
   - Sales (Cr)

---

### Page 7: Amenity & Value Analysis

**Visuals:**

1. **Scatter Plot**: Amenity Impact
   - X-axis: `amenity_score`
   - Y-axis: `ticket_price_cr`
   - Size: `booking_flag`
   - Color: `amenity_category`

2. **Column Chart**: Amenity vs Booking
   - X-axis: `amenity_category`
   - Y-axis: `Booking Conversion Rate`

3. **KPI Grid**: Value Metrics
   - Avg Amenity Score
   - Avg Value Score
   - High Value Deals
   - Premium Properties %

4. **Table**: Best Value Properties
   - Project ID
   - Market
   - Configuration
   - Price (Cr)
   - Amenity Score
   - Value Score

---

### Page 8: Buyer Insights

**Visuals:**

1. **Pie Chart**: Buyer Type Mix
   - Legend: `buyer_type`
   - Values: `Total Projects`

2. **Clustered Column**: Buyer Preferences
   - X-axis: `buyer_type`
   - Y-axis: `Total Projects`
   - Legend: `configuration`

3. **Sentiment Gauge**: Comment Sentiment
   - Positive %
   - Negative %
   - Neutral %

4. **Table**: Buyer Analysis
   - Buyer Type
   - Count
   - Avg Price
   - Conversion %
   - Top Configuration

---

### Page 9: Investment Opportunities

**Visuals:**

1. **Scatter Plot**: Investment Matrix
   - X-axis: `investment_attractiveness`
   - Y-axis: `booking_flag`
   - Size: `ticket_price_cr`
   - Color: `micro_market`

2. **Top N**: High Investment Score Projects
   - Filter: Top 20 by Investment Score
   - Display: Project details

3. **Heat Map**: Market Opportunity
   - Rows: `micro_market`
   - Columns: `configuration`
   - Values: `Avg Investment Score`

4. **Cards**: Opportunity Metrics
   - High Investment Count
   - Premium Properties
   - Ready to Move Units
   - Best Value Deals

---

### Page 10: Possession & Timeline

**Visuals:**

1. **Column Chart**: Possession Status
   - X-axis: `possession_status`
   - Y-axis: `Total Projects`
   - Color: `booking_status`

2. **Line Chart**: Timeline Impact
   - X-axis: `possession_months`
   - Y-axis: `Booking Conversion Rate`

3. **Table**: Possession Analysis
   - Status
   - Count
   - Booking Rate
   - Avg Price

4. **Calendar Heatmap**: Inquiry Pattern
   - Date: `inquiry_date`
   - Values: `Total Projects`

---

## 5. Best Practices

### Performance Optimization

1. **Import vs DirectQuery**
   - Use **Import** mode for better performance (dataset size: ~100K rows)
   - Refresh: Schedule daily/weekly refreshes

2. **Aggregations**
   - Use summary tables for high-level dashboards
   - Create aggregated tables in SQL for frequently used metrics

3. **Reduce Visual Count**
   - Maximum 6-8 visuals per page
   - Use bookmarks for multiple views

4. **Optimize DAX**
   - Use variables (VAR) for better performance
   - Avoid complex calculated columns; prefer measures

### Design Guidelines

1. **Color Scheme**
   - Primary: Blue (#1F4E78)
   - Secondary: Orange (#FF6F00)
   - Success: Green (#4CAF50)
   - Warning: Yellow (#FFC107)
   - Danger: Red (#F44336)

2. **Typography**
   - Title: 18-20pt, Bold
   - Headers: 14-16pt, Bold
   - Body: 10-12pt, Regular

3. **Layout**
   - Use consistent margins (20-30px)
   - Align visuals to grid
   - Group related visuals

4. **Interactivity**
   - Add drill-through pages
   - Use bookmarks for different views
   - Enable sync slicers across pages
   - Add tooltips with additional context

### User Experience

1. **Navigation**
   - Add navigation buttons between pages
   - Create a home page with overview
   - Use page navigator visual

2. **Filters**
   - Keep filters visible on each page
   - Use cascading filters where applicable
   - Add "Clear All Filters" button

3. **Documentation**
   - Add help text boxes
   - Include data dictionary page
   - Document update frequency

4. **Accessibility**
   - Use alt text for visuals
   - Ensure sufficient color contrast
   - Add data labels for clarity

---

## 6. Export and Sharing

### Publish to Power BI Service

1. Click **Publish** in Power BI Desktop
2. Select workspace
3. Configure scheduled refresh
4. Share dashboard link

### Export Options

1. **PDF Export**: File → Export to PDF
2. **PowerPoint**: File → Export to PowerPoint
3. **Excel**: Export data from visuals
4. **Image**: Export visual as image

### Row-Level Security (Optional)

```dax
// Example: Restrict by builder
[builder] = USERNAME()

// Example: Restrict by market
[micro_market] IN {"Whitefield", "Electronic City"}
```

---

## Troubleshooting

### Common Issues

1. **Connection Errors**
   - Verify database path/credentials
   - Check firewall settings
   - Ensure database service is running

2. **Slow Performance**
   - Reduce visual count
   - Use aggregated tables
   - Optimize DAX measures

3. **Data Refresh Failures**
   - Check data source connectivity
   - Verify credentials
   - Review error logs

---

## Next Steps

1. Create the visuals as described above
2. Test all DAX measures
3. Validate data accuracy
4. Get user feedback
5. Iterate and improve

---

**Last Updated**: 2025-11-18
**Version**: 1.0
