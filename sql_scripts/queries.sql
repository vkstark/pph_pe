-- ============================================================================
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
