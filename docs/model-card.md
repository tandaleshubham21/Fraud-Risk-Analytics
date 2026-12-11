# Model card — synthetic transaction risk

## Intended use
Educational demonstration of supervised logistic risk scoring, SQL monitoring, and cost-sensitive alert threshold selection. Not intended for live fraud decisions or customer profiling.

## Data
The generator in analysis.py creates transactions from a specified random seed. Labels are simulated using risk indicators that the model also receives as inputs. The three independent draws use seeds 101 (8,000 training records), 102 (3,000 validation records), and 103 (3,000 held-out records). Transaction IDs are local to each split.

## Method
Four binary indicators plus intercept, logistic regression fitted by full-batch gradient descent with L2 regularization on non-intercept coefficients. The validation threshold minimizes the illustrative cost under a 10% alert-rate constraint. The held-out test does not determine the threshold.

## Cost assumptions
INR 100 per alert (review effort) and INR 1,500 per missed simulated positive. These are scenario inputs, not actual fraud losses or measured expenses. The fixed threshold is not a guarantee of future capacity compliance; monitor drift and actual review workload.

## Test performance
119 simulated positives out of 3,000 (3.97%). ROC AUC 0.7926, average precision 0.1300. The advanced policy flags 279 transactions, catches 40 simulated positives, and misses 79. Precision is 14.34%; recall is 33.61%. This is not strong enough for unreviewed production decisions.

## Limitations and controls
- Synthetic labels are generated using a simplified known mechanism, so evaluation is not external validation.
- Model features are deliberately limited; no calibration assessment or uncertainty intervals are provided.
- Higher alert volume increases workload; precision remains low.
- Channel alert rates are uneven; some indicators apply only to online channels by construction.
- Use manual review, privacy controls, governed real data, temporal validation, monitoring, and appropriate bias assessment before considering real deployment.
