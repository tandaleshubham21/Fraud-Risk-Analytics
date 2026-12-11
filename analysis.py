"""Deterministic synthetic transaction risk case study; Python standard library only."""
import csv
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def generate(n=2000, seed=42):
    rng = random.Random(seed)
    records = []
    for i in range(1, n + 1):
        channel = rng.choice(['web', 'mobile', 'store'])
        amount = round(rng.lognormvariate(7, 1.1), 2)
        hour = rng.randrange(24)
        new_device = int(channel != 'store' and rng.random() < .14)
        country_mismatch = int(channel != 'store' and rng.random() < .08)
        # Simulated labels, not actual fraud or learned probabilities.
        p = min(.85, .012 + .12*new_device + .18*country_mismatch + .06*(amount >= 5000) + .035*(hour < 5))
        label = int(rng.random() < p)
        records.append((i, channel, amount, hour, new_device, country_mismatch, label))
    return records

def main():
    rows = generate()
    assert len(rows) == len({r[0] for r in rows}) == 2000
    assert rows == generate()
    with (ROOT/'transactions.csv').open('w', newline='') as f:
        w=csv.writer(f); w.writerow(['transaction_id','channel','amount_inr','hour','new_device','country_mismatch','is_fraud']); w.writerows(rows)
    conn = sqlite3.connect(':memory:')
    conn.executescript('CREATE TABLE transactions(transaction_id INTEGER PRIMARY KEY, channel TEXT, amount_inr REAL, hour INTEGER, new_device INTEGER, country_mismatch INTEGER, is_fraud INTEGER);')
    conn.executemany('INSERT INTO transactions VALUES(?,?,?,?,?,?,?)', rows)
    conn.executescript((ROOT/'analysis.sql').read_text())
    results = {}
    for view in ['portfolio_kpis','channel_risk','rule_evaluation']:
        cur = conn.execute(f'SELECT * FROM {view}')
        cols = [d[0] for d in cur.description]; data=cur.fetchall(); results[view]=data
        with (ROOT/f'{view}.csv').open('w', newline='') as f:
            w=csv.writer(f); w.writerow(cols); w.writerows(data)
        print(view, cols, data)
    assert sum(r[1] for r in results['channel_risk']) == len(rows)
    tp, fp, tn, fn, precision, recall = results['rule_evaluation'][0]
    assert tp+fp+tn+fn == len(rows)
    assert 0 <= precision <= 1 and 0 <= recall <= 1
    print('PASS: deterministic data, unique IDs, reconciled channel totals and confusion matrix')

if __name__ == '__main__':
    main()
