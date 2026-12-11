"""Synthetic fraud model, validation-selected policy, and held-out evaluation."""
import csv
import math
import sqlite3
from collections import Counter
from pathlib import Path
from analysis import generate

ROOT = Path(__file__).resolve().parent
CAPACITY = .10
REVIEW_COST = 100
MISS_COST = 1500


def features(row):
    _, _, amount, hour, device, mismatch, _ = row
    return (1, device, mismatch, int(amount >= 5000), int(hour < 5))


def sigmoid(z):
    return 1 / (1 + math.exp(-max(-35, min(35, z))))


def fit(rows, steps=1500, lr=.5):
    groups = Counter((features(r), r[-1]) for r in rows)
    w = [0.0] * 5
    for _ in range(steps):
        g = [0.0] * 5
        for (x, y), n in groups.items():
            error = (sigmoid(sum(a*b for a, b in zip(w, x))) - y) * n
            for j in range(5):
                g[j] += error*x[j]
        w = [v-lr*(g[j]/len(rows)+(.0001*v if j else 0)) for j,v in enumerate(w)]
    return w


def scored(rows, weights):
    return [(r, sigmoid(sum(a*b for a,b in zip(weights, features(r))))) for r in rows]


def evaluate(rows, flags):
    pairs = list(zip(rows, flags))
    assert len(pairs) == len(rows)
    tp = sum(r[-1] and f for r,f in pairs)
    fp = sum(not r[-1] and f for r,f in pairs)
    fn = sum(r[-1] and not f for r,f in pairs)
    tn = len(rows)-tp-fp-fn
    alerts = tp+fp
    return dict(n=len(rows), alerts=alerts, alert_rate=alerts/len(rows), tp=tp, fp=fp, tn=tn, fn=fn,
                precision=tp/alerts if alerts else 0, recall=tp/(tp+fn) if tp+fn else 0,
                cost=REVIEW_COST*alerts+MISS_COST*fn)


def choose_threshold(validation):
    rows = [r for r,_ in validation]
    candidates = sorted({p for _,p in validation}|{1.0})
    options=[]
    for t in candidates:
        m=evaluate(rows,[p>=t for _,p in validation])
        if m['alert_rate'] <= CAPACITY:
            options.append((m['cost'],m['alerts'],t))
    return min(options)[2]


def ranking_metrics(scores):
    groups=Counter((p,r[-1]) for r,p in scores)
    positives=sum(r[-1] for r,_ in scores)
    negatives=len(scores)-positives
    tp=fp=0; ap=auc=0.0
    for p in sorted({p for _,p in scores},reverse=True):
        pos,neg=groups[p,1],groups[p,0]
        old_tpr=tp/positives
        tp+=pos; fp+=neg
        ap+=(pos/positives)*tp/(tp+fp)
        auc+=(neg/negatives)*(old_tpr+tp/positives)/2
    return ap,auc


def write_csv(path, rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def main():
    train=generate(8000,101); val=generate(3000,102); test=generate(3000,103)
    weights=fit(train)
    validation=scored(val,weights); threshold=choose_threshold(validation)
    heldout=scored(test,weights)
    rows=[]
    for name,data in [('validation',validation),('test',heldout)]:
        records=[r for r,_ in data]
        for policy,flags in [('baseline_2_indicators',[sum(features(r)[1:])>=2 for r in records]),
                             ('logistic_policy',[p>=threshold for _,p in data])]:
            rows.append(dict(split=name,policy=policy,**evaluate(records,flags)))
    out=ROOT/'results';out.mkdir(exist_ok=True)
    write_csv(out/'policy_comparison.csv',rows)
    ap,auc=ranking_metrics(heldout)
    write_csv(out/'model_metrics.csv',[dict(threshold=threshold,test_average_precision=ap,test_roc_auc=auc,
            test_prevalence=sum(r[-1] for r in test)/len(test),capacity_target=CAPACITY,review_cost=REVIEW_COST,miss_cost=MISS_COST)])
    write_csv(out/'coefficients.csv',[dict(feature=n,coefficient=w) for n,w in zip(['intercept','new_device','country_mismatch','high_amount','early_hour'],weights)])
    conn=sqlite3.connect(':memory:')
    conn.execute('CREATE TABLE scored(transaction_id INTEGER PRIMARY KEY,channel TEXT,amount_inr REAL,score REAL,flag INTEGER,label INTEGER)')
    conn.executemany('INSERT INTO scored VALUES(?,?,?,?,?,?)',[(r[0],r[1],r[2],p,int(p>=threshold),r[-1]) for r,p in heldout])
    conn.executescript((ROOT/'advanced.sql').read_text())
    for view in ['channel_monitoring','review_queue']:
        cur=conn.execute(f'SELECT * FROM {view}'); names=[c[0] for c in cur.description]
        data=[dict(zip(names,r)) for r in cur.fetchall()]
        if data: write_csv(out/f'{view}.csv',data)
    assert sum(r['n'] for r in rows if r['split']=='test')==6000
    assert rows[1]['alert_rate']<=CAPACITY
    assert all(r['tp']+r['fp']+r['tn']+r['fn']==r['n'] for r in rows)
    assert 0<=ap<=1 and 0<=auc<=1
    print('PASS: validation capacity, confusion matrices and ranking metrics')
    for r in rows: print(r)
    print('threshold',threshold,'AP',ap,'ROC AUC',auc)

if __name__=='__main__': main()
