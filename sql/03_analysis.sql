-- Run against the optional local database created with python build.py --db
SELECT * FROM portfolio_matrix ORDER BY aug_group, sep_group;

-- Net change equals entries less exits. A nonzero residual needs investigation.
WITH totals AS (
    SELECT month_no, SUM(two_plus) AS n, SUM(entered) AS entered, SUM(exited) AS exited
    FROM monthly GROUP BY month_no
)
SELECT *, n - LAG(n) OVER (ORDER BY month_no) - entered + exited AS residual
FROM totals ORDER BY month_no;

-- Holding September at a non-positive code, check the gradient across prior months.
SELECT * FROM prior_history WHERE sep_group = 0 ORDER BY months_delayed;

-- Sensitivity: keep all original September codes separate.
SELECT sep, COUNT(*) AS clients, SUM(default_next) AS defaults,
       ROUND(AVG(default_next), 6) AS default_rate
FROM clients GROUP BY sep ORDER BY sep;
