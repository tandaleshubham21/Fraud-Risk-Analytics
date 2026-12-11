<div align="center">

# 🛡️ Fraud Risk Analytics | Flagship Portfolio
**Decision science · SQL analytics · Interpretable machine learning**

**Portfolio owner & maintainer: [Shubham Tandale](https://github.com/tandaleshubham21)**

A reproducible transaction-risk case study, from rule-based screening to validation-selected risk scoring and analyst review prioritization.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Data](https://img.shields.io/badge/Data-Synthetic-0d9488?style=flat-square)
![ML](https://img.shields.io/badge/ML-Logistic%20Regression-8b5cf6?style=flat-square)

[Portfolio index](PORTFOLIO.md) · [Model card](docs/model-card.md) · [Advanced results](results/) · [GitHub profile](https://github.com/tandaleshubham21)

</div>

## Executive summary

The project demonstrates how to compare a rule-based screening policy with a learned risk score while accounting for alert capacity, missed cases, and review effort. All records and labels are synthetic; nothing here establishes real-world fraud detection performance.

## Advanced experiment — 14,000 transactions

Train on 8,000 records, select a threshold on 3,000 validation records, then evaluate on a separate 3,000-record held-out test set.

| Held-out metric | Baseline: two indicators | Advanced logistic policy |
| --- | ---: | ---: |
| Alerts | 182 | 279 |
| Alert rate | 6.07% | 9.30% |
| Simulated positives detected | 24 | 40 |
| Missed positives | 95 | 79 |
| Precision | 13.19% | 14.34% |
| Recall | 20.17% | 33.61% |
| Illustrative cost | ₹160,700 | ₹146,400 |

The advanced policy detects 16 additional simulated positives with 97 extra alerts. Under the assumed costs (₹100 per review, ₹1,500 per missed positive), test cost is 8.9% lower. Recall improves by 13.45 percentage points before rounding. The validation alert rate is 8.97%, below the 10% target; the test rate is 9.30%. This constraint was selected on validation, not enforced as a hard cap on future data.

**Ranking metrics:** ROC AUC 0.7926; average precision 0.1300; held-out prevalence 3.97%. Precision is still low, and the advanced policy misses most simulated positives.

![Advanced policy comparison](assets/advanced-comparison.svg)

## Architecture

```mermaid
flowchart TD
 A[Synthetic data generator] --> B[Training set]
 A --> C[Validation set]
 A --> D[Held-out test set]
 B --> E[Logistic model fitting]
 E --> F[Validation scoring]
 C --> F
 F --> G[Capacity constrained threshold]
 E --> H[Test scoring]
 D --> H
 G --> H
 H --> I[SQL monitoring and ranked review queue]
 H --> J[Baseline and advanced policy comparison]
```

## Run the project

Python 3.9+ with SQLite window-function support. No third-party dependencies.

```bash
git clone https://github.com/tandaleshubham21/Fraud-Risk-Analytics.git
cd Fraud-Risk-Analytics
python analysis.py
python advanced.py
```

The baseline generates its transaction dataset and CSV summaries. The advanced experiment exports policy metrics, coefficients, channel monitoring and a ranked review queue to results/. Both runs were executed locally with their validation checks passing.

| Component | Purpose |
| --- | --- |
| [analysis.py](analysis.py) / [analysis.sql](analysis.sql) | Original baseline, data generation and SQLite KPIs |
| [advanced.py](advanced.py) | Logistic model, independent data draws, threshold optimization and ranking metrics |
| [advanced.sql](advanced.sql) | Channel monitoring, ROW_NUMBER and cumulative exposure using SQL window functions |
| [Policy comparison](results/policy_comparison.csv) | Validation and held-out confusion matrices, costs and recall |
| [Model metrics](results/model_metrics.csv) | Threshold, AUC and average precision |
| [Coefficients](results/coefficients.csv) | Interpretable model weights |
| [Channel monitoring](results/channel_monitoring.csv) | Alerts, detected cases and flagged transaction value by channel |
| [Model card](docs/model-card.md) | Scope, assumptions, limitations and oversight |
| [Portfolio index](PORTFOLIO.md) | All seven portfolio projects |

## Original baseline (preserved)

The separate 2,000-transaction experiment produces ₹39.74 lakh in simulated transaction value, 68 simulated positives, 123 alerts, 20 true positives, 16.26% precision and 29.41% recall. See [baseline metrics](portfolio_kpis.csv), [rule evaluation](rule_evaluation.csv), and [verification log](verification.txt). These are not the same samples as the advanced experiment and should not be used for a direct policy comparison.

![Original channel risk summary](risk_summary.svg)

## Skills demonstrated

SQL aggregation and window functions · Python data pipelines · logistic regression from first principles · validation/test separation · imbalanced classification metrics · cost-sensitive decision analysis · explainable model coefficients · analyst prioritization · documentation.

## Responsible interpretation

The generator's synthetic labels depend on the same indicators provided to the model. This experiment cannot prove generalization to actual fraud. Cost assumptions are illustrative, and production use would need calibrated models, governed real data, temporal testing, monitoring and human review. See the [model card](docs/model-card.md).

---

**Maintained by Shubham Tandale** · [Explore the full analytics portfolio](PORTFOLIO.md)
