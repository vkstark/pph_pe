-- PhonePe Pulse Database Schema (SQLite Version)

-- Drop tables if they exist
DROP TABLE IF EXISTS aggregated_transaction;
DROP TABLE IF EXISTS aggregated_user;
DROP TABLE IF EXISTS aggregated_user_device;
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
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_type TEXT NOT NULL,
    transaction_count INTEGER NOT NULL,
    transaction_amount REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_agg_trans_state_year_quarter ON aggregated_transaction(state, year, quarter);
CREATE INDEX idx_agg_trans_type ON aggregated_transaction(transaction_type);

-- Aggregated User Data
CREATE TABLE aggregated_user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    registered_users INTEGER,
    app_opens INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_agg_user_state_year_quarter ON aggregated_user(state, year, quarter);

-- Aggregated User Device Data
CREATE TABLE aggregated_user_device (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    brand TEXT NOT NULL,
    user_count INTEGER NOT NULL,
    user_percentage REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_agg_user_dev_state_year_quarter ON aggregated_user_device(state, year, quarter);
CREATE INDEX idx_agg_user_dev_brand ON aggregated_user_device(brand);

-- Aggregated Insurance Data
CREATE TABLE aggregated_insurance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_type TEXT NOT NULL,
    transaction_count INTEGER NOT NULL,
    transaction_amount REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_agg_ins_state_year_quarter ON aggregated_insurance(state, year, quarter);

-- =====================================
-- MAP TABLES (Hover Data)
-- =====================================

-- Map Transaction Data (District Level)
CREATE TABLE map_transaction (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT NOT NULL,
    district TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count INTEGER NOT NULL,
    transaction_amount REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_map_trans_state_district ON map_transaction(state, district);
CREATE INDEX idx_map_trans_year_quarter ON map_transaction(year, quarter);

-- Map User Data (District Level)
CREATE TABLE map_user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT NOT NULL,
    district TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    registered_users INTEGER NOT NULL,
    app_opens INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_map_user_state_district ON map_user(state, district);
CREATE INDEX idx_map_user_year_quarter ON map_user(year, quarter);

-- Map Insurance Data (District Level)
CREATE TABLE map_insurance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT NOT NULL,
    district TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count INTEGER NOT NULL,
    transaction_amount REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_map_ins_state_district ON map_insurance(state, district);
CREATE INDEX idx_map_ins_year_quarter ON map_insurance(year, quarter);

-- =====================================
-- TOP TABLES (Rankings)
-- =====================================

-- Top Transaction by District
CREATE TABLE top_transaction_district (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT NOT NULL,
    district TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count INTEGER NOT NULL,
    transaction_amount REAL NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_top_trans_dist_state_year_quarter ON top_transaction_district(state, year, quarter);
CREATE INDEX idx_top_trans_dist_district ON top_transaction_district(district);

-- Top Transaction by Pincode
CREATE TABLE top_transaction_pincode (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT NOT NULL,
    pincode TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count INTEGER NOT NULL,
    transaction_amount REAL NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_top_trans_pin_state_year_quarter ON top_transaction_pincode(state, year, quarter);
CREATE INDEX idx_top_trans_pin_pincode ON top_transaction_pincode(pincode);

-- Top User by District
CREATE TABLE top_user_district (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT NOT NULL,
    district TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    registered_users INTEGER NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_top_user_dist_state_year_quarter ON top_user_district(state, year, quarter);
CREATE INDEX idx_top_user_dist_district ON top_user_district(district);

-- Top User by Pincode
CREATE TABLE top_user_pincode (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT NOT NULL,
    pincode TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    registered_users INTEGER NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_top_user_pin_state_year_quarter ON top_user_pincode(state, year, quarter);
CREATE INDEX idx_top_user_pin_pincode ON top_user_pincode(pincode);

-- Top Insurance by District
CREATE TABLE top_insurance_district (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT NOT NULL,
    district TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count INTEGER NOT NULL,
    transaction_amount REAL NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_top_ins_dist_state_year_quarter ON top_insurance_district(state, year, quarter);
CREATE INDEX idx_top_ins_dist_district ON top_insurance_district(district);

-- Top Insurance by Pincode
CREATE TABLE top_insurance_pincode (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state TEXT NOT NULL,
    pincode TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    transaction_count INTEGER NOT NULL,
    transaction_amount REAL NOT NULL,
    rank_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_top_ins_pin_state_year_quarter ON top_insurance_pincode(state, year, quarter);
CREATE INDEX idx_top_ins_pin_pincode ON top_insurance_pincode(pincode);
