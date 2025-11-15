-- PhonePe Pulse Database Schema

-- Drop tables if they exist
DROP TABLE IF EXISTS aggregated_transaction;
DROP TABLE IF EXISTS aggregated_user;
DROP TABLE IF EXISTS aggregated_insurance;
DROP TABLE IF EXISTS map_transaction;
DROP TABLE IF EXISTS map_user;
DROP TABLE IF EXISTS map_insurance;
DROP TABLE IF EXISTS top_transaction_district;
DROP TABLE IF EXISTS top_transaction_pincode;
DROP TABLE IF EXISTS top_user_district;
DROP TABLE IF EXISTS top_user_pincode;
DROP TABLE IF EXISTS top_insurance_district;
DROP TABLE IF EXISTS top_insurance_pincode;

-- =====================================
-- AGGREGATED TABLES
-- =====================================

-- Aggregated Transaction Data
CREATE TABLE aggregated_transaction (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100),
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_type VARCHAR(100) NOT NULL,
    transaction_count BIGINT NOT NULL,
    transaction_amount DECIMAL(20, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_year_quarter (state, year, quarter),
    INDEX idx_transaction_type (transaction_type)
);

-- Aggregated User Data
CREATE TABLE aggregated_user (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100),
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    registered_users BIGINT,
    app_opens BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_year_quarter (state, year, quarter)
);

-- Aggregated User Device Data
CREATE TABLE aggregated_user_device (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100),
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    brand VARCHAR(100) NOT NULL,
    user_count BIGINT NOT NULL,
    user_percentage DECIMAL(10, 6),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_year_quarter (state, year, quarter),
    INDEX idx_brand (brand)
);

-- Aggregated Insurance Data
CREATE TABLE aggregated_insurance (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100),
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_type VARCHAR(100) NOT NULL,
    transaction_count BIGINT NOT NULL,
    transaction_amount DECIMAL(20, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_year_quarter (state, year, quarter)
);

-- =====================================
-- MAP TABLES (Hover Data)
-- =====================================

-- Map Transaction Data (District Level)
CREATE TABLE map_transaction (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count BIGINT NOT NULL,
    transaction_amount DECIMAL(20, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_district (state, district),
    INDEX idx_year_quarter (year, quarter)
);

-- Map User Data (District Level)
CREATE TABLE map_user (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    registered_users BIGINT NOT NULL,
    app_opens BIGINT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_district (state, district),
    INDEX idx_year_quarter (year, quarter)
);

-- Map Insurance Data (District Level)
CREATE TABLE map_insurance (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count BIGINT NOT NULL,
    transaction_amount DECIMAL(20, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_district (state, district),
    INDEX idx_year_quarter (year, quarter)
);

-- =====================================
-- TOP TABLES (Rankings)
-- =====================================

-- Top Transaction by District
CREATE TABLE top_transaction_district (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count BIGINT NOT NULL,
    transaction_amount DECIMAL(20, 2) NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_year_quarter (state, year, quarter),
    INDEX idx_district (district)
);

-- Top Transaction by Pincode
CREATE TABLE top_transaction_pincode (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count BIGINT NOT NULL,
    transaction_amount DECIMAL(20, 2) NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_year_quarter (state, year, quarter),
    INDEX idx_pincode (pincode)
);

-- Top User by District
CREATE TABLE top_user_district (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    registered_users BIGINT NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_year_quarter (state, year, quarter),
    INDEX idx_district (district)
);

-- Top User by Pincode
CREATE TABLE top_user_pincode (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    registered_users BIGINT NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_year_quarter (state, year, quarter),
    INDEX idx_pincode (pincode)
);

-- Top Insurance by District
CREATE TABLE top_insurance_district (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count BIGINT NOT NULL,
    transaction_amount DECIMAL(20, 2) NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_year_quarter (state, year, quarter),
    INDEX idx_district (district)
);

-- Top Insurance by Pincode
CREATE TABLE top_insurance_pincode (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    state VARCHAR(100) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count BIGINT NOT NULL,
    transaction_amount DECIMAL(20, 2) NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_state_year_quarter (state, year, quarter),
    INDEX idx_pincode (pincode)
);
