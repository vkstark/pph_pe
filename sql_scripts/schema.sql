-- ============================================================================
-- Bengaluru Luxury Housing - Database Schema
-- ============================================================================
-- This script creates the database schema for the Bengaluru housing analysis
-- Database: MySQL/MariaDB compatible
-- ============================================================================

-- Drop database if exists (use with caution in production)
-- DROP DATABASE IF EXISTS bengaluru_housing;

-- Create database
CREATE DATABASE IF NOT EXISTS bengaluru_housing
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

-- Use the database
USE bengaluru_housing;

-- ============================================================================
-- Main Table: housing_data
-- ============================================================================
-- This table contains all the housing project data with engineered features

DROP TABLE IF EXISTS housing_data;

CREATE TABLE housing_data (
    -- Primary Key
    id INT AUTO_INCREMENT PRIMARY KEY,

    -- Identification
    project_id VARCHAR(20) UNIQUE NOT NULL,

    -- Location Information
    micro_market VARCHAR(100) NOT NULL,
    market_popularity_score INT,
    market_price_level VARCHAR(20),

    -- Builder Information
    builder VARCHAR(100) NOT NULL,
    builder_booking_rate DECIMAL(5, 2),
    builder_premium_score DECIMAL(6, 2),
    builder_size VARCHAR(20),
    builder_project_count INT,
    builder_market_count INT,

    -- Property Details
    configuration VARCHAR(20) NOT NULL,
    bhk_count DECIMAL(3, 1),
    is_penthouse TINYINT(1) DEFAULT 0,
    super_builtup_area INT NOT NULL,
    size_category VARCHAR(20),
    parking_slots INT,
    parking_adequacy VARCHAR(20),
    floor_preference VARCHAR(20),
    facing VARCHAR(20),

    -- Pricing Information
    ticket_price_cr DECIMAL(10, 2) NOT NULL,
    price_per_sqft DECIMAL(10, 2),
    price_category VARCHAR(20),
    price_vs_market_pct DECIMAL(10, 2),

    -- Amenities
    amenity_score INT,
    amenity_category VARCHAR(20),
    amenity_value_score DECIMAL(5, 2),

    -- Possession
    possession_status VARCHAR(50),
    possession_months INT,

    -- Booking Information
    booking_status VARCHAR(20) NOT NULL,
    booking_flag TINYINT(1) DEFAULT 0,
    inquiry_stage VARCHAR(20),
    conversion_score DECIMAL(5, 2),

    -- Temporal Information
    purchase_quarter VARCHAR(10),
    quarter_number INT,
    financial_year VARCHAR(10),
    inquiry_date DATE,
    inquiry_year INT,
    inquiry_month INT,
    inquiry_month_name VARCHAR(20),
    days_since_inquiry INT,

    -- Sales Channel and Buyer
    sales_channel VARCHAR(50),
    buyer_type VARCHAR(20),

    -- Comments and Sentiment
    buyer_comments TEXT,
    comment_sentiment VARCHAR(20),
    has_comments TINYINT(1) DEFAULT 0,

    -- Composite Scores
    is_premium_property TINYINT(1) DEFAULT 0,
    investment_attractiveness DECIMAL(5, 2),
    high_value_deal TINYINT(1) DEFAULT 0,

    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    -- Indexes for better query performance
    INDEX idx_micro_market (micro_market),
    INDEX idx_builder (builder),
    INDEX idx_configuration (configuration),
    INDEX idx_booking_status (booking_status),
    INDEX idx_purchase_quarter (purchase_quarter),
    INDEX idx_buyer_type (buyer_type),
    INDEX idx_price_category (price_category),
    INDEX idx_inquiry_date (inquiry_date),
    INDEX idx_booking_flag (booking_flag),
    INDEX idx_financial_year (financial_year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Summary Tables (Optional - for better performance on dashboards)
-- ============================================================================

-- Builder Performance Summary
DROP TABLE IF EXISTS builder_summary;

CREATE TABLE builder_summary (
    id INT AUTO_INCREMENT PRIMARY KEY,
    builder VARCHAR(100) UNIQUE NOT NULL,
    total_projects INT,
    total_sales_cr DECIMAL(15, 2),
    avg_ticket_price_cr DECIMAL(10, 2),
    total_bookings INT,
    booking_rate DECIMAL(5, 2),
    avg_amenity_score DECIMAL(5, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_booking_rate (booking_rate),
    INDEX idx_total_sales (total_sales_cr)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Micro Market Summary
DROP TABLE IF EXISTS market_summary;

CREATE TABLE market_summary (
    id INT AUTO_INCREMENT PRIMARY KEY,
    micro_market VARCHAR(100) UNIQUE NOT NULL,
    total_projects INT,
    total_sales_cr DECIMAL(15, 2),
    avg_ticket_price_cr DECIMAL(10, 2),
    total_bookings INT,
    booking_rate DECIMAL(5, 2),
    avg_amenity_score DECIMAL(5, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_booking_rate (booking_rate),
    INDEX idx_total_sales (total_sales_cr)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Quarterly Trends
DROP TABLE IF EXISTS quarterly_trends;

CREATE TABLE quarterly_trends (
    id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_quarter VARCHAR(10) UNIQUE NOT NULL,
    quarter_number INT,
    financial_year VARCHAR(10),
    total_inquiries INT,
    total_bookings INT,
    booking_rate DECIMAL(5, 2),
    total_sales_cr DECIMAL(15, 2),
    avg_ticket_price_cr DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_quarter_number (quarter_number),
    INDEX idx_financial_year (financial_year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Configuration Performance
DROP TABLE IF EXISTS configuration_summary;

CREATE TABLE configuration_summary (
    id INT AUTO_INCREMENT PRIMARY KEY,
    configuration VARCHAR(20) UNIQUE NOT NULL,
    total_projects INT,
    total_sales_cr DECIMAL(15, 2),
    avg_ticket_price_cr DECIMAL(10, 2),
    avg_price_per_sqft DECIMAL(10, 2),
    total_bookings INT,
    booking_rate DECIMAL(5, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_booking_rate (booking_rate)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Views for Common Queries
-- ============================================================================

-- View: Active Bookings
CREATE OR REPLACE VIEW v_active_bookings AS
SELECT
    project_id,
    micro_market,
    builder,
    configuration,
    ticket_price_cr,
    amenity_score,
    purchase_quarter,
    buyer_type,
    sales_channel
FROM housing_data
WHERE booking_status = 'Booked';

-- View: Premium Properties
CREATE OR REPLACE VIEW v_premium_properties AS
SELECT
    project_id,
    micro_market,
    builder,
    configuration,
    ticket_price_cr,
    price_per_sqft,
    amenity_score,
    is_premium_property,
    investment_attractiveness
FROM housing_data
WHERE is_premium_property = 1
ORDER BY investment_attractiveness DESC;

-- View: Market Analysis
CREATE OR REPLACE VIEW v_market_analysis AS
SELECT
    micro_market,
    COUNT(*) as total_projects,
    SUM(ticket_price_cr) as total_sales_cr,
    AVG(ticket_price_cr) as avg_price_cr,
    SUM(booking_flag) as total_bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
    AVG(amenity_score) as avg_amenity_score
FROM housing_data
GROUP BY micro_market
ORDER BY total_sales_cr DESC;

-- View: Builder Performance
CREATE OR REPLACE VIEW v_builder_performance AS
SELECT
    builder,
    COUNT(*) as total_projects,
    SUM(ticket_price_cr) as total_sales_cr,
    AVG(ticket_price_cr) as avg_ticket_cr,
    SUM(booking_flag) as total_bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
    AVG(amenity_score) as avg_amenity_score
FROM housing_data
GROUP BY builder
ORDER BY total_sales_cr DESC;

-- View: Quarterly Performance
CREATE OR REPLACE VIEW v_quarterly_performance AS
SELECT
    purchase_quarter,
    quarter_number,
    financial_year,
    COUNT(*) as total_inquiries,
    SUM(booking_flag) as total_bookings,
    ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
    SUM(ticket_price_cr) as total_sales_cr,
    AVG(ticket_price_cr) as avg_ticket_cr
FROM housing_data
GROUP BY purchase_quarter, quarter_number, financial_year
ORDER BY quarter_number;

-- ============================================================================
-- Stored Procedures (Optional - for common operations)
-- ============================================================================

DELIMITER //

-- Procedure to refresh builder summary
CREATE PROCEDURE refresh_builder_summary()
BEGIN
    TRUNCATE TABLE builder_summary;

    INSERT INTO builder_summary (
        builder, total_projects, total_sales_cr, avg_ticket_price_cr,
        total_bookings, booking_rate, avg_amenity_score
    )
    SELECT
        builder,
        COUNT(*) as total_projects,
        ROUND(SUM(ticket_price_cr), 2) as total_sales_cr,
        ROUND(AVG(ticket_price_cr), 2) as avg_ticket_price_cr,
        SUM(booking_flag) as total_bookings,
        ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
        ROUND(AVG(amenity_score), 2) as avg_amenity_score
    FROM housing_data
    GROUP BY builder;
END //

-- Procedure to refresh market summary
CREATE PROCEDURE refresh_market_summary()
BEGIN
    TRUNCATE TABLE market_summary;

    INSERT INTO market_summary (
        micro_market, total_projects, total_sales_cr, avg_ticket_price_cr,
        total_bookings, booking_rate, avg_amenity_score
    )
    SELECT
        micro_market,
        COUNT(*) as total_projects,
        ROUND(SUM(ticket_price_cr), 2) as total_sales_cr,
        ROUND(AVG(ticket_price_cr), 2) as avg_ticket_price_cr,
        SUM(booking_flag) as total_bookings,
        ROUND(SUM(booking_flag) * 100.0 / COUNT(*), 2) as booking_rate,
        ROUND(AVG(amenity_score), 2) as avg_amenity_score
    FROM housing_data
    GROUP BY micro_market;
END //

-- Procedure to refresh all summaries
CREATE PROCEDURE refresh_all_summaries()
BEGIN
    CALL refresh_builder_summary();
    CALL refresh_market_summary();
END //

DELIMITER ;

-- ============================================================================
-- Initial Data Quality Constraints (Optional)
-- ============================================================================

-- Add check constraints (MySQL 8.0+)
-- ALTER TABLE housing_data
-- ADD CONSTRAINT chk_amenity_score CHECK (amenity_score >= 0 AND amenity_score <= 100),
-- ADD CONSTRAINT chk_ticket_price CHECK (ticket_price_cr > 0),
-- ADD CONSTRAINT chk_area CHECK (super_builtup_area > 0);

-- ============================================================================
-- Grant Permissions (Adjust based on your user setup)
-- ============================================================================

-- Example: Grant access to a powerbi user
-- CREATE USER IF NOT EXISTS 'powerbi_user'@'%' IDENTIFIED BY 'your_password';
-- GRANT SELECT ON bengaluru_housing.* TO 'powerbi_user'@'%';
-- FLUSH PRIVILEGES;

-- ============================================================================
-- End of Schema
-- ============================================================================
