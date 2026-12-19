"""Compute stratified comparisons per 1,000 assigned accounts using integer cents."""
from math import sqrt
from statistics import mean, variance
from pathlib import Path
import csv
import json

from simulate import ARMS, BANDS, simulate

ROOT = Path(__file__).resolve().parent
ALL = "All customers"


def difference(treatment, control, scale):
    """Equally weighted strata. Variances add across independent arms and strata."""
    diffs, variances = [], []
    for t, c in zip(treatment, control, strict=True):
        diffs.append(mean(t) - mean(c))
        variances.append(variance(t) / len(t) + variance(c) / len(c))
    point = mean(diffs) * scale
    margin = 1.96 * sqrt(sum(variances)) / len(diffs) * scale
    return tuple(round(x, 2) for x in (point, point - margin, point + margin))


def compare(groups, band, arm, price=5):
    bands = BANDS if band == ALL else (band,)
    def values(which, metric):
        return [[metric(x) for x in groups[b, which]] for b in bands]
    def delta(metric, scale):
        return difference(values(arm, metric), values(ARMS[0], metric), scale)
    rows = [r for b in bands for r in groups[b, arm]]
    n = len(rows)
    count = lambda k: sum(r[k] for r in rows)
    paid = count("paid")
    lift, low, high = delta(lambda x: x["paid"], 100)
    if arm == ARMS[0]:
        low = high = 0.0
    # 1,000 accounts / 100 cents per dollar
    net, lower, upper = delta(lambda x: x["fees"] - x["delivery_cost"] - price * 100 * x["awards"], 10)
    if arm == ARMS[0]:
        lower = upper = 0.0
    inc_fees = delta(lambda x: x["fees"], 10)[0]
    extra = paid - sum(x["paid"] for b in bands for x in groups[b, ARMS[0]])
    spend = count("delivery_cost") / 100 + price * count("awards")
    return dict(segment=band, arm=arm, reward_usd=price if arm == "Reward" else 0,
                assigned=n, reached=count("reached"), paid=paid, holdout_paid=paid-extra,
                rate=round(100*paid/n, 2), lift=lift, lift_lo=low, lift_hi=high,
                d7=count("d7"), d30=count("d30"), awards=count("awards"),
                inc_fees=inc_fees, spend=round(1000*spend/n, 2), net=net,
                net_lo=lower, net_hi=upper, cost_per_extra=round(spend/extra, 2) if extra > 0 else None)


def calculate():
    db = simulate()
    db.executescript((ROOT / "sql/outcomes.sql").read_text())
    groups = {(b, a): [] for b in BANDS for a in ARMS}
    for r in db.execute("SELECT * FROM outcomes ORDER BY id"):
        groups[r["band"], r["arm"]].append(r)
    db.close()
    assert len({len(v) for v in groups.values()}) == 1
    return [compare(groups, b, a, price) for b in (ALL,) + BANDS for a in ARMS
            for price in (range(11) if a == "Reward" else [0])]


def build():
    data = calculate()
    with (ROOT / "results/effects.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, data[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
    (ROOT / "docs/effects.csv").write_bytes((ROOT / "results/effects.csv").read_bytes())
    template = (ROOT / "dashboard.html").read_text()
    (ROOT / "docs/index.html").write_text(template.replace("/*DATA*/[]", json.dumps(data, ensure_ascii=False)))


if __name__ == "__main__":
    build()
