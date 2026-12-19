[Sebastian Guo](https://github.com/SebGuo) &nbsp; / &nbsp; **M04** &nbsp; / &nbsp; Lifecycle analytics &nbsp; / &nbsp; [Case study](https://sebguo.github.io/cases/m04/) · [Portfolio](https://sebguo.github.io/)

# Customer Lifecycle & Reactivation

**[Interactive dashboard ↗](https://sebguo.github.io/customer-reactivation-analytics/)** · [SQL](sql/outcomes.sql) · [Results](results/effects.csv) · [Assumptions](simulate.py)

[![Paid returns versus holdout and sensitivity to reward cost](dashboard-preview.jpg)](https://sebguo.github.io/customer-reactivation-analytics/)

**Reactivation and reward economics. Should we pay customers to come back?** The simulated $5 offer produced the most returns and the lowest net contribution. I would test email against in-app messaging before paying for another reward campaign.

| Group | Assigned | Paid returns within 14 days | Lift vs holdout | Extra fees per 1,000 | Cost per 1,000 | Net per 1,000 |
|---|---:|---:|---:|---:|---:|---:|
| Holdout | 3,000 | 295 | — | — | — | — |
| Email | 3,000 | 396 | +3.37 pp | $300.99 | $50.00 | **+$250.99** |
| In-app | 3,000 | 388 | +3.10 pp | $259.70 | $20.00 | **+$239.70** |
| Email + $5 | 3,000 | 538 | +8.10 pp | $348.25 | $946.67 | **−$598.42** |

All figures are synthetic. pp means percentage points. Values use unrounded inputs. A form submission records interest. A qualifying return requires a fee-paying trade.

## The decision behind the numbers

The offer paid 538 customers. The holdout suggests about 295 might have returned anyway, leaving an estimated 243 additional returns. Paying every qualifier plus message costs brings the cost to **$11.69 per additional return**. At the observed response, the reward breaks even near **$1.66**. The slider changes cost alone. A cheaper offer would need its own test.

Email and in-app differ by just $11.29 per 1,000. Their individual intervals against holdout do not establish which channel wins. For the next test, randomise between those two channels and retain a no-contact group. Set a minimum worthwhile net gain before choosing the sample size. Track opt-outs and sustained activity as guardrails.

## What I worked on

I segmented UK customers, configured reactivation emails and pop-ups, reviewed campaign participation and estimated incentive costs. This independent exercise reconstructs how I would evaluate that work. The experiment, customer histories and economics are simulated. No production export, contact list or historical experiment results are included. This population is independent of the [acquisition case](https://github.com/SebGuo/exchange-growth-analytics).

## How to read the experiment

1. **Before contact.** The fictional population has prior paid activity and meets contact and campaign criteria. Time since the last paid trade defines three bands of 30–59, 60–89 and 90–179 days. Each band has 1,000 randomly assigned accounts per arm.
2. **Intention to treat.** Count everyone assigned, even when email delivery fails or the in-app prompt goes unseen. Send costs are $0.05 per email assignment and $0.02 per in-app assignment. The offer is attached to the account, so eligible returners receive it even if delivery fails.
3. **Paid return.** The first trade with a positive retained fee on UTC days 0–13 qualifies once. Exclude waived fills. Day 7 and day 30 activity are measured on those exact days after return. Follow-up through day 43 covers every qualifying return. Conditional repeat rates are descriptive because the offer changes who returns.
4. **Economics.** For every assigned account, sum retained fees after partner payouts on days 0–29, including late returns. Subtract send and reward costs. Compare mean contribution with holdout and multiply by 1,000. This excludes fixed costs and longer-term value. Cost per extra return is blank if lift is non-positive.
5. **Uncertainty.** Equal-weight the three balanced strata. Approximate 95% intervals use the sum of independent sample variances divided by arm sizes within each stratum, aggregated with squared weights. Comparisons share a control. Intervals are pointwise, with no multiple-testing adjustment.

The generator specifies response rates, repeat probabilities and fee ranges. The estimates demonstrate a method under those assumptions. Real rollout decisions would require randomisation checks, duplicate-contact controls and observed costs.

## Reproduce

Python 3.10+ and its standard library, including SQLite. Run from the repository root.

```sh
python analysis.py
python -m unittest -v
```

Open [docs/index.html](docs/index.html) locally with its adjacent stylesheet, or use the dashboard above. [analysis.py](analysis.py) regenerates the results and embeds aggregates in the page. The CSV includes all offer costs from $0 through $10. Select one price before comparing arms. Do not sum segments with the overall row.
