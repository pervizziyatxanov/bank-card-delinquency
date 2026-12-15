-- Keep zero and negative bills visible. Integer comparisons avoid floating point
-- ambiguity at exactly 50% and 90%. The top band includes bills above the limit.
CREATE VIEW cohorts AS
SELECT client_id,
       CASE WHEN sep_bill <= 0 THEN 0
            WHEN 2 * sep_bill < credit_limit THEN 1
            WHEN 10 * sep_bill < 9 * credit_limit THEN 2
            ELSE 3 END AS band,
       CASE WHEN aug <= 0 THEN 0 WHEN aug = 1 THEN 1 ELSE 2 END AS aug_group,
       CASE WHEN sep <= 0 THEN 0 WHEN sep = 1 THEN 1 ELSE 2 END AS sep_group,
       MAX(sep_bill, 0) AS positive_bill_ntd,
       default_next
FROM clients;

-- One record per client per statement month. Band always refers to September.
CREATE VIEW history AS
WITH long_form AS (
    SELECT client_id, 4 AS month_no, apr AS code FROM clients
    UNION ALL SELECT client_id, 5, may FROM clients
    UNION ALL SELECT client_id, 6, jun FROM clients
    UNION ALL SELECT client_id, 7, jul FROM clients
    UNION ALL SELECT client_id, 8, aug FROM clients
    UNION ALL SELECT client_id, 9, sep FROM clients
)
SELECT client_id, month_no, code, band,
       LAG(code) OVER (PARTITION BY client_id ORDER BY month_no) AS prev_code
FROM long_form JOIN cohorts USING (client_id);

-- Stock of 2+ codes and the two flows across the threshold.
-- April has no observed previous month, so its flow numbers are NULL.
CREATE VIEW monthly AS
SELECT band, month_no, COUNT(*) AS clients,
       SUM(code >= 2) AS two_plus,
       SUM(CASE WHEN prev_code IS NOT NULL THEN prev_code < 2 AND code >= 2 END) AS entered,
       SUM(CASE WHEN prev_code IS NOT NULL THEN prev_code >= 2 AND code < 2 END) AS exited,
       SUM(code = 1) AS code_one
FROM history
GROUP BY band, month_no;

CREATE VIEW transitions AS
SELECT band, aug_group, sep_group, COUNT(*) AS clients,
       SUM(default_next) AS defaults, SUM(positive_bill_ntd) AS positive_bill_ntd
FROM cohorts
GROUP BY band, aug_group, sep_group;

-- Among clients in each August group, what fraction moved to each September group?
-- The separate default_rate always uses the population within that cell.
CREATE VIEW portfolio_matrix AS
WITH cells AS (
    SELECT aug_group, sep_group, SUM(clients) AS n, SUM(defaults) AS defaults
    FROM transitions GROUP BY aug_group, sep_group
)
SELECT aug_group, sep_group, n, defaults,
       ROUND(1.0 * n / SUM(n) OVER (PARTITION BY aug_group), 6) AS transition_share,
       ROUND(1.0 * defaults / n, 6) AS default_rate
FROM cells;

-- Same September code group, different earlier histories.
CREATE VIEW prior_history AS
WITH per_client AS (
    SELECT client_id, SUM(code >= 2) AS months_delayed
    FROM history WHERE month_no < 9 GROUP BY client_id
)
SELECT sep_group, months_delayed, COUNT(*) AS clients, SUM(default_next) AS defaults,
       ROUND(AVG(default_next), 6) AS default_rate
FROM per_client JOIN cohorts USING (client_id)
GROUP BY sep_group, months_delayed;
