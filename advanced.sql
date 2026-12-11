-- Held-out monitoring and ranked analyst queue. Labels are not exposed in the queue.
CREATE VIEW channel_monitoring AS
SELECT channel, COUNT(*) AS volume, SUM(flag) AS alerts,
       ROUND(100.0*AVG(flag),2) AS alert_pct,
       SUM(label) AS simulated_fraud, SUM(flag*label) AS detected,
       ROUND(SUM(amount_inr*flag),2) AS flagged_value_inr
FROM scored GROUP BY channel;

CREATE VIEW review_queue AS
SELECT ROW_NUMBER() OVER (ORDER BY score DESC, amount_inr DESC, transaction_id) AS priority,
       transaction_id, channel, amount_inr, ROUND(score,6) AS risk_score,
       ROUND(SUM(amount_inr) OVER (ORDER BY score DESC, amount_inr DESC, transaction_id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),2) AS cumulative_flagged_value_inr
FROM scored WHERE flag=1;
