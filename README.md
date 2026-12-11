<div align="center">

# 🛡️ Transaction Fraud Risk Analytics
**SQL · Python · Risk analytics · Business intelligence**

A reproducible educational case study exploring transaction screening and analyst review workload.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Data](https://img.shields.io/badge/Data-Synthetic-0d9488?style=flat-square)

![Channel risk summary](risk_summary.svg)

</div>

## Business problem
How can transaction-monitoring teams prioritize cases for review while understanding the trade-off between detected suspicious transactions and false positives?

## Dataset and method
The 2,000 transactions are entirely **synthetic**, generated deterministically using seed 42. Simulated labels depend on a defined probability formula using amount, hour, new device and country mismatch. The screening rule flags records with at least two of these four risk indicators. This is not evidence of real-world fraud patterns or production detection performance.

## Results from the included run

| Metric | Value |
|---|---:|
| Transactions | 2,000 |
| Transaction value | ₹3,973,805.25 |
| Simulated fraud cases | 68 (3.40%) |
| Alerts | 123 (6.15%) |
| True positives | 20 |
| False positives | 103 |
| Missed simulated fraud cases | 48 |
| Precision | 16.26% |
| Recall | 29.41% |

Mobile and web have higher simulated fraud rates partly because the simulation assigns some indicators only to online channels. The rule misses most simulated cases and generates substantial review workload: alert volume alone is not a reliable success metric.

## Run locally
Requires Python 3.9+; no third-party packages required.

```bash
git clone https://github.com/tandaleshubham21/Fraud-Risk-Analytics.git
cd Fraud-Risk-Analytics
python analysis.py
```

This generates transactions.csv locally, executes SQLite views, exports results and checks deterministic generation, unique IDs, channel reconciliation and confusion-matrix totals.

## Repository guide

| File | Purpose |
|---|---|
| [analysis.py](analysis.py) | Synthetic data generator and SQL runner |
| [analysis.sql](analysis.sql) | Screening, KPI, channel and evaluation views |
| [portfolio_kpis.csv](portfolio_kpis.csv) | Portfolio metrics |
| [channel_risk.csv](channel_risk.csv) | Channel analysis |
| [rule_evaluation.csv](rule_evaluation.csv) | Confusion-matrix results |
| [verification.txt](verification.txt) | Recorded successful local run |
| [risk_summary.svg](risk_summary.svg) | Visualization of the recorded results |

## Next steps
Compare alternative rule thresholds using a separate simulated validation dataset, incorporate review capacity constraints, and assess false-negative and false-positive costs. A real deployment requires governed historical data, validation, monitoring and human oversight.

---

**Shubham Tandale** · [More analytics projects](https://github.com/tandaleshubham21) · Educational synthetic-data case study
