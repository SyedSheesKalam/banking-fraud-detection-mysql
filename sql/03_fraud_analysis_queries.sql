-- Banking Fraud Analysis Queries (Beginner -> Intermediate SQL)
-- Covers: GROUP BY, HAVING, JOINs, CASE WHEN, basic CTE, and one simple LAG().

USE banking_fraud_simple;

-- 1. Overall KPI Summary: Total transactions, total volume, and fraud rate
SELECT
    COUNT(*) AS total_txns,
    SUM(is_fraud) AS fraud_txns,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct,
    ROUND(SUM(amount), 2) AS total_amount_pkr,
    ROUND(SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END), 2) AS fraud_amount_pkr
FROM transactions;


-- 2. Fraud Breakdown by City (GROUP BY + ORDER BY)
SELECT
    city,
    COUNT(*) AS total_txns,
    SUM(is_fraud) AS fraud_txns,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct,
    ROUND(SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END), 2) AS fraud_amount_pkr
FROM transactions
GROUP BY city
ORDER BY fraud_txns DESC, total_txns DESC;


-- 3. Fraud Breakdown by Payment Channel
SELECT
    channel,
    COUNT(*) AS total_txns,
    SUM(is_fraud) AS fraud_txns,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct,
    ROUND(AVG(amount), 2) AS avg_txn_amount
FROM transactions
GROUP BY channel
ORDER BY fraud_rate_pct DESC;


-- 4. Merchant Category Risk (JOIN + GROUP BY)
SELECT
    m.category,
    m.is_high_risk,
    COUNT(t.txn_id) AS total_txns,
    SUM(CASE WHEN t.status = 'declined' THEN 1 ELSE 0 END) AS declined_txns,
    SUM(t.is_fraud) AS fraud_txns,
    ROUND(100.0 * SUM(t.is_fraud) / COUNT(t.txn_id), 2) AS fraud_rate_pct
FROM transactions t
JOIN merchants m ON t.merchant_id = m.merchant_id
GROUP BY m.category, m.is_high_risk
ORDER BY fraud_rate_pct DESC, declined_txns DESC;


-- 5. Unusually High Transactions (amount > 2x customer's monthly income)
SELECT
    t.txn_id,
    c.full_name,
    c.city,
    c.monthly_income,
    t.amount,
    ROUND(t.amount / c.monthly_income, 2) AS income_multiple,
    m.merchant_name,
    t.is_fraud
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
JOIN merchants m ON t.merchant_id = m.merchant_id
WHERE t.amount > (c.monthly_income * 2)
ORDER BY income_multiple DESC;


-- 6. Late-Night Transactions (12:00 AM to 5:59 AM)
SELECT
    CASE
        WHEN HOUR(txn_date) BETWEEN 0 AND 5 THEN 'Late Night (12AM-5AM)'
        ELSE 'Day / Evening (6AM-11PM)'
    END AS time_bucket,
    COUNT(*) AS total_txns,
    SUM(is_fraud) AS fraud_txns,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct
FROM transactions
GROUP BY time_bucket;


-- 7. Repeat Declined Transactions (Customers with 2+ declined txns)
SELECT
    c.customer_id,
    c.full_name,
    c.city,
    COUNT(*) AS declined_count,
    ROUND(SUM(t.amount), 2) AS total_declined_amount,
    SUM(t.is_fraud) AS fraud_txns
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
WHERE t.status = 'declined'
GROUP BY c.customer_id, c.full_name, c.city
HAVING COUNT(*) >= 2
ORDER BY declined_count DESC;


-- 8. Simple Rule-Based Risk Flag (CTE + CASE WHEN)
-- Easy, readable business logic anyone can follow in Excel or SQL.
WITH flagged AS (
    SELECT
        t.txn_id,
        c.full_name,
        t.txn_date,
        t.amount,
        t.channel,
        t.country,
        m.is_high_risk,
        CASE
            WHEN t.country <> 'Pakistan' AND m.is_high_risk = 1 THEN 'High Risk'
            WHEN t.amount > c.monthly_income * 2 THEN 'High Risk'
            WHEN HOUR(t.txn_date) BETWEEN 0 AND 5 AND t.amount >= 50000 THEN 'Medium Risk'
            WHEN t.status = 'declined' THEN 'Medium Risk'
            ELSE 'Low Risk'
        END AS risk_level,
        t.is_fraud
    FROM transactions t
    JOIN customers c ON t.customer_id = c.customer_id
    JOIN merchants m ON t.merchant_id = m.merchant_id
)
SELECT
    risk_level,
    COUNT(*) AS txn_count,
    SUM(is_fraud) AS actual_fraud_count,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_hit_rate_pct
FROM flagged
GROUP BY risk_level
ORDER BY fraud_hit_rate_pct DESC;


-- 9. (Intermediate Bonus) Quick Country Jump Check using LAG()
-- Spots transactions where the same customer switches country within 60 minutes.
WITH txn_with_prev AS (
    SELECT
        txn_id,
        customer_id,
        txn_date,
        city,
        country,
        amount,
        LAG(country)  OVER (PARTITION BY customer_id ORDER BY txn_date) AS prev_country,
        LAG(txn_date) OVER (PARTITION BY customer_id ORDER BY txn_date) AS prev_date
    FROM transactions
)
SELECT
    p.txn_id,
    c.full_name,
    p.prev_country,
    p.country AS current_country,
    TIMESTAMPDIFF(MINUTE, p.prev_date, p.txn_date) AS minutes_apart,
    p.amount
FROM txn_with_prev p
JOIN customers c ON p.customer_id = c.customer_id
WHERE p.prev_country IS NOT NULL
  AND p.country <> p.prev_country
  AND TIMESTAMPDIFF(MINUTE, p.prev_date, p.txn_date) <= 60
ORDER BY minutes_apart ASC;
