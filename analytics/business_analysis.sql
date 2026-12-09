
-- ==========================================
-- NEXUS BUSINESS INTELLIGENCE ANALYTICS
-- ==========================================

-- 1. TOTAL REVENUE
SELECT
    ROUND(SUM(amount), 2) AS total_revenue
FROM payments
WHERE payment_status = 'Paid';


-- 2. MONTHLY REVENUE
SELECT
    strftime('%Y-%m', payment_date) AS revenue_month,
    ROUND(SUM(amount), 2) AS monthly_revenue
FROM payments
WHERE payment_status = 'Paid'
GROUP BY revenue_month
ORDER BY revenue_month;


-- 3. REVENUE BY SUBSCRIPTION PLAN
SELECT
    pl.plan_name,
    COUNT(DISTINCT s.subscription_id) AS subscriptions,
    ROUND(SUM(p.amount), 2) AS total_revenue
FROM payments p
JOIN subscriptions s
    ON p.subscription_id = s.subscription_id
JOIN plans pl
    ON s.plan_id = pl.plan_id
WHERE p.payment_status = 'Paid'
GROUP BY pl.plan_name
ORDER BY total_revenue DESC;


-- 4. REVENUE BY COUNTRY
SELECT
    c.country,
    ROUND(SUM(p.amount), 2) AS total_revenue
FROM payments p
JOIN subscriptions s
    ON p.subscription_id = s.subscription_id
JOIN customers c
    ON s.customer_id = c.customer_id
WHERE p.payment_status = 'Paid'
GROUP BY c.country
ORDER BY total_revenue DESC;


-- 5. PAYMENT PERFORMANCE
SELECT
    payment_status,
    COUNT(*) AS payment_count,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM payments),
        2
    ) AS percentage
FROM payments
GROUP BY payment_status;


-- 6. CUSTOMER SUBSCRIPTION SUMMARY
SELECT
    c.customer_id,
    c.country,
    COUNT(DISTINCT s.subscription_id) AS subscription_count,
    ROUND(SUM(
        CASE
            WHEN p.payment_status = 'Paid' THEN p.amount
            ELSE 0
        END
    ), 2) AS total_paid
FROM customers c
LEFT JOIN subscriptions s
    ON c.customer_id = s.customer_id
LEFT JOIN payments p
    ON s.subscription_id = p.subscription_id
GROUP BY c.customer_id, c.country
ORDER BY total_paid DESC;


-- 7. TOP 10 CUSTOMERS BY REVENUE
SELECT
    c.customer_id,
    c.country,
    ROUND(SUM(p.amount), 2) AS total_revenue
FROM customers c
JOIN subscriptions s
    ON c.customer_id = s.customer_id
JOIN payments p
    ON s.subscription_id = p.subscription_id
WHERE p.payment_status = 'Paid'
GROUP BY c.customer_id, c.country
ORDER BY total_revenue DESC
LIMIT 10;


-- 8. CHURN ANALYSIS
SELECT
    churned,
    COUNT(*) AS customer_count,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM customer_outcomes),
        2
    ) AS percentage
FROM customer_outcomes
GROUP BY churned;
