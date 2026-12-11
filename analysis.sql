-- Educational rule screening, not production fraud detection.
CREATE VIEW screened AS
SELECT *, CASE WHEN new_device + country_mismatch + (amount_inr >= 5000) + (hour < 5) >= 2 THEN 1 ELSE 0 END AS flag
FROM transactions;
CREATE VIEW portfolio_kpis AS
SELECT COUNT(*) AS transactions, ROUND(SUM(amount_inr),2) AS total_value_inr,
SUM(is_fraud) AS simulated_fraud_count, ROUND(100.0*AVG(is_fraud),2) AS simulated_fraud_pct,
SUM(flag) AS flagged_count, ROUND(100.0*AVG(flag),2) AS flagged_pct FROM screened;
CREATE VIEW channel_risk AS
SELECT channel, COUNT(*) AS transactions, SUM(is_fraud) AS simulated_fraud_count,
ROUND(100.0*AVG(is_fraud),2) AS simulated_fraud_pct, ROUND(SUM(amount_inr),2) AS total_value_inr
FROM screened GROUP BY channel ORDER BY simulated_fraud_pct DESC;
CREATE VIEW rule_evaluation AS
WITH counts AS (SELECT
SUM(flag=1 AND is_fraud=1) AS tp, SUM(flag=1 AND is_fraud=0) AS fp,
SUM(flag=0 AND is_fraud=0) AS tn, SUM(flag=0 AND is_fraud=1) AS fn FROM screened)
SELECT tp,fp,tn,fn,ROUND(1.0*tp/NULLIF(tp+fp,0),4) AS precision,
ROUND(1.0*tp/NULLIF(tp+fn,0),4) AS recall FROM counts;
