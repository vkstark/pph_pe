"""
PhonePe Pulse Business Analysis Queries

This module contains SQL queries for various business analysis use cases.
"""

# ============================================================================
# TRANSACTION ANALYSIS QUERIES
# ============================================================================

# 1. Overall transaction trends by quarter
TRANSACTION_TRENDS_QUARTERLY = """
SELECT
    year,
    quarter,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount,
    ROUND(SUM(transaction_amount) / SUM(transaction_count), 2) as avg_transaction_value
FROM aggregated_transaction
WHERE state IS NOT NULL
GROUP BY year, quarter
ORDER BY year, quarter;
"""

# 2. Transaction trends by payment category
TRANSACTION_BY_CATEGORY = """
SELECT
    transaction_type,
    year,
    quarter,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount
FROM aggregated_transaction
WHERE state IS NOT NULL
GROUP BY transaction_type, year, quarter
ORDER BY transaction_type, year, quarter;
"""

# 3. Top performing states by transaction volume
TOP_STATES_BY_VOLUME = """
SELECT
    state,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount,
    ROUND(SUM(transaction_amount) / SUM(transaction_count), 2) as avg_transaction_value
FROM aggregated_transaction
WHERE state IS NOT NULL
GROUP BY state
ORDER BY total_amount DESC
LIMIT 10;
"""

# 4. Top performing states by transaction count
TOP_STATES_BY_COUNT = """
SELECT
    state,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount,
    ROUND(SUM(transaction_amount) / SUM(transaction_count), 2) as avg_transaction_value
FROM aggregated_transaction
WHERE state IS NOT NULL
GROUP BY state
ORDER BY total_transactions DESC
LIMIT 10;
"""

# 5. Year-over-year growth analysis
YOY_GROWTH_ANALYSIS = """
WITH yearly_stats AS (
    SELECT
        year,
        SUM(transaction_count) as total_transactions,
        SUM(transaction_amount) as total_amount
    FROM aggregated_transaction
    WHERE state IS NOT NULL
    GROUP BY year
)
SELECT
    year,
    total_transactions,
    total_amount,
    LAG(total_transactions) OVER (ORDER BY year) as prev_year_transactions,
    LAG(total_amount) OVER (ORDER BY year) as prev_year_amount,
    ROUND(((total_transactions - LAG(total_transactions) OVER (ORDER BY year)) * 100.0 /
           LAG(total_transactions) OVER (ORDER BY year)), 2) as transaction_growth_pct,
    ROUND(((total_amount - LAG(total_amount) OVER (ORDER BY year)) * 100.0 /
           LAG(total_amount) OVER (ORDER BY year)), 2) as amount_growth_pct
FROM yearly_stats
ORDER BY year;
"""

# 6. Payment category distribution
PAYMENT_CATEGORY_DISTRIBUTION = """
SELECT
    transaction_type,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount,
    ROUND(SUM(transaction_count) * 100.0 /
          (SELECT SUM(transaction_count) FROM aggregated_transaction WHERE state IS NOT NULL), 2)
        as transaction_percentage,
    ROUND(SUM(transaction_amount) * 100.0 /
          (SELECT SUM(transaction_amount) FROM aggregated_transaction WHERE state IS NOT NULL), 2)
        as amount_percentage
FROM aggregated_transaction
WHERE state IS NOT NULL
GROUP BY transaction_type
ORDER BY total_amount DESC;
"""

# ============================================================================
# USER ANALYSIS QUERIES
# ============================================================================

# 7. User growth trends
USER_GROWTH_TRENDS = """
SELECT
    year,
    quarter,
    SUM(registered_users) as total_registered_users,
    SUM(app_opens) as total_app_opens,
    ROUND(SUM(app_opens) * 1.0 / SUM(registered_users), 2) as avg_app_opens_per_user
FROM aggregated_user
WHERE state IS NOT NULL
GROUP BY year, quarter
ORDER BY year, quarter;
"""

# 8. Top states by user base
TOP_STATES_BY_USERS = """
SELECT
    state,
    SUM(registered_users) as total_users,
    SUM(app_opens) as total_app_opens,
    ROUND(SUM(app_opens) * 1.0 / SUM(registered_users), 2) as avg_app_opens_per_user
FROM aggregated_user
WHERE state IS NOT NULL
GROUP BY state
ORDER BY total_users DESC
LIMIT 10;
"""

# 9. Device brand analysis
DEVICE_BRAND_ANALYSIS = """
SELECT
    brand,
    SUM(user_count) as total_users,
    ROUND(AVG(user_percentage), 2) as avg_market_share
FROM aggregated_user_device
WHERE state IS NOT NULL
GROUP BY brand
ORDER BY total_users DESC
LIMIT 15;
"""

# 10. User engagement by state
USER_ENGAGEMENT_BY_STATE = """
SELECT
    state,
    year,
    SUM(registered_users) as registered_users,
    SUM(app_opens) as app_opens,
    ROUND(SUM(app_opens) * 1.0 / SUM(registered_users), 2) as engagement_ratio
FROM aggregated_user
WHERE state IS NOT NULL
GROUP BY state, year
ORDER BY state, year;
"""

# ============================================================================
# INSURANCE ANALYSIS QUERIES
# ============================================================================

# 11. Insurance transaction trends
INSURANCE_TRENDS = """
SELECT
    year,
    quarter,
    SUM(transaction_count) as total_insurance_transactions,
    SUM(transaction_amount) as total_insurance_amount,
    ROUND(SUM(transaction_amount) / SUM(transaction_count), 2) as avg_premium
FROM aggregated_insurance
WHERE state IS NOT NULL
GROUP BY year, quarter
ORDER BY year, quarter;
"""

# 12. Top states for insurance
TOP_STATES_INSURANCE = """
SELECT
    state,
    SUM(transaction_count) as total_policies,
    SUM(transaction_amount) as total_premium_collected,
    ROUND(SUM(transaction_amount) / SUM(transaction_count), 2) as avg_premium_per_policy
FROM aggregated_insurance
WHERE state IS NOT NULL
GROUP BY state
ORDER BY total_premium_collected DESC
LIMIT 10;
"""

# ============================================================================
# GEOGRAPHICAL ANALYSIS QUERIES
# ============================================================================

# 13. Top districts by transaction volume
TOP_DISTRICTS_TRANSACTION = """
SELECT
    state,
    district,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount
FROM map_transaction
GROUP BY state, district
ORDER BY total_amount DESC
LIMIT 20;
"""

# 14. Top pincodes by transaction volume
TOP_PINCODES_TRANSACTION = """
SELECT
    state,
    pincode,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount
FROM top_transaction_pincode
GROUP BY state, pincode
ORDER BY total_amount DESC
LIMIT 20;
"""

# 15. District-wise user distribution
DISTRICT_USER_DISTRIBUTION = """
SELECT
    state,
    district,
    SUM(registered_users) as total_users,
    SUM(app_opens) as total_app_opens
FROM map_user
GROUP BY state, district
ORDER BY total_users DESC
LIMIT 20;
"""

# ============================================================================
# COMPARATIVE ANALYSIS QUERIES
# ============================================================================

# 16. State comparison: Transactions vs Users
STATE_TRANSACTION_USER_COMPARISON = """
SELECT
    COALESCE(t.state, u.state) as state,
    COALESCE(t.total_transactions, 0) as total_transactions,
    COALESCE(t.total_amount, 0) as total_amount,
    COALESCE(u.total_users, 0) as total_users,
    ROUND(COALESCE(t.total_amount, 0) * 1.0 / COALESCE(u.total_users, 1), 2) as amount_per_user,
    ROUND(COALESCE(t.total_transactions, 0) * 1.0 / COALESCE(u.total_users, 1), 2) as transactions_per_user
FROM
    (SELECT state, SUM(transaction_count) as total_transactions, SUM(transaction_amount) as total_amount
     FROM aggregated_transaction WHERE state IS NOT NULL GROUP BY state) t
FULL OUTER JOIN
    (SELECT state, SUM(registered_users) as total_users
     FROM aggregated_user WHERE state IS NOT NULL GROUP BY state) u
ON t.state = u.state
ORDER BY total_amount DESC;
"""

# 17. Quarterly performance comparison
QUARTERLY_PERFORMANCE = """
SELECT
    year,
    quarter,
    'Transactions' as category,
    SUM(transaction_amount) as value
FROM aggregated_transaction
WHERE state IS NOT NULL
GROUP BY year, quarter

UNION ALL

SELECT
    year,
    quarter,
    'Insurance' as category,
    SUM(transaction_amount) as value
FROM aggregated_insurance
WHERE state IS NOT NULL
GROUP BY year, quarter

ORDER BY year, quarter, category;
"""

# 18. Transaction type preference by state
TRANSACTION_TYPE_BY_STATE = """
SELECT
    state,
    transaction_type,
    SUM(transaction_count) as transactions,
    SUM(transaction_amount) as amount,
    ROUND(SUM(transaction_amount) * 100.0 /
          SUM(SUM(transaction_amount)) OVER (PARTITION BY state), 2) as percentage_of_state_total
FROM aggregated_transaction
WHERE state IS NOT NULL
GROUP BY state, transaction_type
ORDER BY state, amount DESC;
"""

# ============================================================================
# CUSTOMER SEGMENTATION QUERIES
# ============================================================================

# 19. High-value transaction states
HIGH_VALUE_STATES = """
SELECT
    state,
    SUM(transaction_count) as total_transactions,
    SUM(transaction_amount) as total_amount,
    ROUND(SUM(transaction_amount) / SUM(transaction_count), 2) as avg_transaction_value
FROM aggregated_transaction
WHERE state IS NOT NULL
GROUP BY state
HAVING avg_transaction_value > (
    SELECT AVG(transaction_amount / transaction_count)
    FROM aggregated_transaction
    WHERE state IS NOT NULL
)
ORDER BY avg_transaction_value DESC;
"""

# 20. User penetration analysis
USER_PENETRATION_ANALYSIS = """
SELECT
    state,
    year,
    SUM(registered_users) as registered_users,
    SUM(transaction_count) as total_transactions,
    ROUND(SUM(transaction_count) * 1.0 / SUM(registered_users), 2) as transactions_per_user,
    ROUND(SUM(transaction_amount) / SUM(registered_users), 2) as amount_per_user
FROM aggregated_transaction t
JOIN aggregated_user u USING (state, year, quarter)
WHERE state IS NOT NULL
GROUP BY state, year
ORDER BY state, year;
"""

# ============================================================================
# FRAUD DETECTION & ANOMALY QUERIES
# ============================================================================

# 21. Unusual transaction patterns (high value, low count)
UNUSUAL_PATTERNS = """
WITH state_stats AS (
    SELECT
        state,
        year,
        quarter,
        SUM(transaction_count) as trans_count,
        SUM(transaction_amount) as trans_amount,
        ROUND(SUM(transaction_amount) / SUM(transaction_count), 2) as avg_value
    FROM aggregated_transaction
    WHERE state IS NOT NULL
    GROUP BY state, year, quarter
),
overall_avg AS (
    SELECT AVG(avg_value) as mean_avg_value,
           AVG(avg_value) + 2 * STDEV(avg_value) as upper_threshold
    FROM state_stats
)
SELECT s.*
FROM state_stats s, overall_avg o
WHERE s.avg_value > o.upper_threshold
ORDER BY s.avg_value DESC;
"""

# 22. Sudden spikes in activity
ACTIVITY_SPIKES = """
WITH quarterly_growth AS (
    SELECT
        state,
        year,
        quarter,
        SUM(transaction_count) as current_transactions,
        LAG(SUM(transaction_count)) OVER (PARTITION BY state ORDER BY year, quarter) as prev_transactions
    FROM aggregated_transaction
    WHERE state IS NOT NULL
    GROUP BY state, year, quarter
)
SELECT
    state,
    year,
    quarter,
    current_transactions,
    prev_transactions,
    ROUND(((current_transactions - prev_transactions) * 100.0 / prev_transactions), 2) as growth_percentage
FROM quarterly_growth
WHERE prev_transactions > 0
  AND ((current_transactions - prev_transactions) * 100.0 / prev_transactions) > 50
ORDER BY growth_percentage DESC;
"""


# Query dictionary for easy access
BUSINESS_QUERIES = {
    'transaction_trends_quarterly': TRANSACTION_TRENDS_QUARTERLY,
    'transaction_by_category': TRANSACTION_BY_CATEGORY,
    'top_states_by_volume': TOP_STATES_BY_VOLUME,
    'top_states_by_count': TOP_STATES_BY_COUNT,
    'yoy_growth': YOY_GROWTH_ANALYSIS,
    'payment_category_distribution': PAYMENT_CATEGORY_DISTRIBUTION,
    'user_growth_trends': USER_GROWTH_TRENDS,
    'top_states_by_users': TOP_STATES_BY_USERS,
    'device_brand_analysis': DEVICE_BRAND_ANALYSIS,
    'user_engagement': USER_ENGAGEMENT_BY_STATE,
    'insurance_trends': INSURANCE_TRENDS,
    'top_states_insurance': TOP_STATES_INSURANCE,
    'top_districts': TOP_DISTRICTS_TRANSACTION,
    'top_pincodes': TOP_PINCODES_TRANSACTION,
    'district_users': DISTRICT_USER_DISTRIBUTION,
    'state_comparison': STATE_TRANSACTION_USER_COMPARISON,
    'quarterly_performance': QUARTERLY_PERFORMANCE,
    'transaction_type_by_state': TRANSACTION_TYPE_BY_STATE,
    'high_value_states': HIGH_VALUE_STATES,
    'user_penetration': USER_PENETRATION_ANALYSIS,
    'unusual_patterns': UNUSUAL_PATTERNS,
    'activity_spikes': ACTIVITY_SPIKES,
}


def get_query(query_name: str) -> str:
    """Get SQL query by name."""
    return BUSINESS_QUERIES.get(query_name, "")


def list_available_queries() -> list:
    """List all available query names."""
    return list(BUSINESS_QUERIES.keys())
