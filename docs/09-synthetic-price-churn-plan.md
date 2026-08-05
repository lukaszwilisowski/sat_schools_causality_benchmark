# Synthetic Price Churn Plan

This doc defines a compact final-chapter example:

```text
Build a synthetic subscription dataset where a price increase causally increases churn, then show when an aggregate estimate is the right business answer and when an individual estimate is the better answer.
```

The purpose is not to prove a real pricing result. The purpose is to generalize the article's school lesson:

```text
The right causal answer depends on the estimand.
```

In the school example, an aggregate `charter -> avg_sat` estimate is often misread as an individual parent decision answer. In the business example, the aggregate question may be exactly right:

```text
If we raise prices for this customer population, how many extra customers churn and what happens to revenue?
```

## Recommended Shape

Use individual customer-month rows as the generated source of truth, then aggregate them into cohort-month rows for the final article table.

This gives two views from the same synthetic world:

- individual view: `price_increase -> churn_next_month` for a customer
- aggregate view: `price_increase_share -> churn_rate` for a cohort-month

The final chapter should primarily show the aggregate view because it contrasts cleanly with the school case. The business may care about total churn and revenue after a population-level price change, not only one customer's conditional response.

## Core Story

A subscription company raises prices for a subset of customers. Customers differ in baseline churn risk because of segment, tenure, usage, plan, discount history, and price sensitivity.

The price increase is real and has a known causal effect:

```text
higher price -> lower perceived value -> higher churn risk
```

The synthetic dataset should include both:

- a clean rollout version where price increases are randomized within segment
- an observational version where high-risk or low-value customers are more likely to receive the price increase

The clean rollout shows what a defensible causal setup looks like. The observational version shows why a naive regression can still be wrong in business data.

## Causal Questions

Question one:

```text
What is the average effect of a price increase on churn probability for individual customers?
```

This is useful for retention targeting, customer support triage, and heterogeneous treatment effect discussion.

Question two:

```text
What is the effect of a price increase rollout on aggregate churn rate and net monthly revenue?
```

This is useful for pricing decisions. It is the better final-chapter contrast because the aggregate estimand is not a mistake here.

## Variables To Simulate

Customer-level variables:

- `customer_id`
- `month`
- `segment`
- `region`
- `plan`
- `tenure_months`
- `monthly_usage`
- `support_tickets`
- `discount_rate`
- `baseline_price`
- `price_increase_pct`
- `new_price`
- `price_sensitivity`
- `competitor_pressure`
- `rollout_group`
- `churn_next_month`
- `monthly_revenue_after_price`

Aggregate cohort-month variables:

- `cohort_id`
- `month`
- `segment`
- `region`
- `plan`
- `rollout_group`
- `customer_count`
- `avg_tenure_months`
- `avg_monthly_usage`
- `avg_discount_rate`
- `avg_price_sensitivity`
- `price_increase_share`
- `avg_price_increase_pct`
- `churn_rate`
- `gross_revenue`
- `retained_revenue`
- `revenue_per_starting_customer`

## Variable Meaning

`price_increase_pct` is the treatment at the customer level. A simple first version can use `0.00` or `0.15`.

`churn_next_month` is the main outcome. It should be measured after the price change, not before it.

`price_sensitivity` is the hidden customer trait that makes some customers more likely to churn after the same price increase.

`segment`, `plan`, `tenure_months`, `monthly_usage`, and `discount_rate` are pre-treatment controls.

`competitor_pressure` is a market shock. In the simple version it can vary by region and month.

`rollout_group` describes the assignment mechanism:

- clean version: randomized within segment, region, and plan
- observational version: depends partly on discount history, usage, and baseline churn risk

## True Data-Generating Graph

Individual-level graph:

```mermaid
flowchart LR
    segment --> plan
    segment --> usage[monthly usage]
    segment --> sensitivity[price sensitivity]
    plan --> baseline_price
    tenure[tenure months] --> usage
    tenure --> churn[churn next month]
    usage --> churn
    tickets[support tickets] --> churn
    discount[discount rate] --> price_treatment[price increase]
    sensitivity --> churn
    sensitivity --> price_treatment
    competitor[competitor pressure] --> churn
    rollout[rollout group] --> price_treatment
    price_treatment --> new_price
    new_price --> churn
```

Aggregate-level graph:

```mermaid
flowchart LR
    segment_mix[segment mix] --> price_share[price increase share]
    segment_mix --> churn_rate
    plan_mix[plan mix] --> price_share
    plan_mix --> churn_rate
    avg_usage[average usage] --> churn_rate
    avg_tenure[average tenure] --> churn_rate
    market[market pressure] --> churn_rate
    price_share --> avg_price_increase[average price increase]
    avg_price_increase --> churn_rate
    avg_price_increase --> revenue[revenue per starting customer]
    churn_rate --> revenue
```

## Formula Sketch

Keep the first version simple and deterministic.

```text
n_customers = 20_000
n_months = 6
seed = 20260805

segment_i ~ Categorical(["small", "midmarket", "enterprise"])
region_i ~ Categorical(["north", "south", "west", "east"])
plan_i ~ Categorical(["basic", "pro", "business"])
tenure_months_i ~ Gamma(shape by segment)
monthly_usage_i ~ lognormal(segment, plan, tenure)
support_tickets_i ~ Poisson(lower when usage is stable)
discount_rate_i ~ Beta(segment, plan)
price_sensitivity_i ~ Normal(segment mean, 1)
competitor_pressure_region_month ~ Normal(0, 1)

baseline_price_i = plan_price * (1 - discount_rate_i)
```

Clean rollout assignment:

```text
price_increase_pct_i_month = 0.15 if randomized rollout_group == 1 and month >= 4 else 0.00
```

Observational assignment:

```text
P(price_increase_i_month = 1) =
  sigmoid(
      -0.4
      + 0.6 * discount_rate_i
      - 0.3 * monthly_usage_i_scaled
      + 0.4 * baseline_churn_risk_i
      + segment_fixed_effect
  )
```

Churn:

```text
baseline_churn_latent =
    -2.8
    - 0.5 * log(tenure_months_i + 1)
    - 0.4 * monthly_usage_i_scaled
    + 0.5 * support_tickets_i_scaled
    + 0.6 * price_sensitivity_i
    + 0.4 * competitor_pressure_region_month
    + segment_fixed_effect

true_price_effect =
    1.2 * price_increase_pct_i_month * price_sensitivity_i
    + 0.8 * price_increase_pct_i_month

P(churn_next_month = 1) =
    sigmoid(baseline_churn_latent + true_price_effect)
```

Revenue:

```text
new_price_i_month = baseline_price_i * (1 + price_increase_pct_i_month)
monthly_revenue_after_price = 0 if churn_next_month else new_price_i_month
```

## Experiments To Implement

### Experiment 1: Naive Individual Model

Use:

```text
churn_next_month ~ price_increase_pct
```

Expected result:

This works only in the clean randomized rollout. In the observational version it can overstate or understate the price effect because price increases are assigned to customers with different baseline churn risk.

### Experiment 2: Adjusted Individual Model

Use:

```text
churn_next_month ~ price_increase_pct
                 + segment
                 + plan
                 + tenure_months
                 + monthly_usage
                 + support_tickets
                 + discount_rate
                 + region
                 + month
```

Expected result:

The adjusted estimate should move closer to the known true average effect, especially in the observational version. It still cannot recover hidden `price_sensitivity` perfectly unless that variable is included or proxied.

### Experiment 3: Aggregate Cohort-Month Model

Aggregate by:

```text
month x segment x region x plan x rollout_group
```

Use:

```text
churn_rate ~ avg_price_increase_pct
           + avg_tenure_months
           + avg_monthly_usage
           + avg_discount_rate
           + segment
           + region
           + plan
           + month
```

Expected result:

This should recover the population-level effect well in the clean rollout and reduce the bias in the adjusted observational version. Use customer-count-weighted WLS because each aggregate row is a rate estimated from a different number of customers. This is the main final-chapter example.

### Experiment 4: Business Outcome Model

Use:

```text
revenue_per_starting_customer ~ avg_price_increase_pct
                              + churn_rate
                              + cohort controls
```

Also compute direct scenario totals:

```text
extra_churn = churn_rate_treated - churn_rate_control
price_gain = retained_revenue_treated - retained_revenue_control
```

Expected result:

The price increase can increase churn and still increase short-term retained revenue, or it can increase churn enough to reduce revenue. The article should show both numbers because "price causes churn" is not the same as "price increase is bad business."

## What To Compare

For each model, report:

- treatment
- outcome
- data level
- assignment mechanism
- controls
- estimated effect
- known true effect
- whether the estimand matches the business question

The key comparison:

```text
school case:
  aggregate estimate was over-read as an individual decision answer

price case:
  aggregate estimate can be the intended business decision answer
```

## Acceptance Checks

The first implementation should print and save:

- true average treatment effect on individual churn probability
- true aggregate effect on cohort churn rate
- naive individual estimate
- adjusted individual estimate
- aggregate cohort-month estimate
- short-term revenue delta
- correlation between treatment assignment and baseline churn risk
- separate results for clean rollout and observational assignment

Expected pattern:

```text
clean rollout:
  naive and adjusted estimates are close to true effect

observational assignment:
  naive estimate is biased
  adjusted estimate improves
  aggregate estimate is useful when cohort composition is controlled
```

## Implementation Plan

Create a new script:

```text
src/sat_causality_benchmark/synthetic_price_churn.py
```

It should:

1. Generate customer-level pre-treatment data.
2. Generate clean rollout treatment assignment.
3. Generate observational treatment assignment.
4. Generate churn outcomes under known coefficients.
5. Aggregate customer-month rows to cohort-month rows.
6. Run naive individual, adjusted individual, aggregate churn, and aggregate revenue models.
7. Save generated data under `data/synthetic_price_churn/`.
8. Save outputs under `data/outputs/synthetic_price_churn/`.

Suggested output files:

- `data/synthetic_price_churn/customer_months.jsonl`
- `data/synthetic_price_churn/cohort_months.jsonl`
- `data/outputs/synthetic_price_churn/model_results.csv`
- `data/outputs/synthetic_price_churn/model_results.md`
- `data/outputs/synthetic_price_churn/true_effect_summary.json`

Add a project script later:

```toml
sat-causality-synthetic-price-churn = "sat_causality_benchmark.synthetic_price_churn:main"
```

## Article Placement

This should be a short final chapter after the school synthetic example.

Suggested article framing:

1. The school example shows a failure mode: an aggregate proxy estimate gets mistaken for an individual mechanism answer.
2. The price example shows the correction: aggregate estimates are not bad by default.
3. The right level is determined by the decision.
4. A pricing team may legitimately ask for aggregate churn and revenue impact.
5. A retention team may need individual risk or segment-level heterogeneity.

The closing lesson should be:

```text
Causal tools do not choose the question for us.
They make a chosen question more explicit.
```

## Self-Analysis

This example is stronger as a final chapter than another education dataset because it changes the lesson from "aggregate data is bad" to the more precise claim: mismatched data level and estimand are bad.

The simplest useful implementation is not a full causal ML system. A deterministic synthetic generator plus OLS/HC3 for customer-month rows and customer-count-weighted WLS/HC3 for cohort-month rows is enough. The goal is explanatory clarity, not production-grade churn modeling.

The biggest risk is making the business example too complex. If the final chapter includes too many segments, formulas, or revenue scenarios, it will distract from the article's main causal point. Keep the public article to one table and one graph:

- table: true effect vs estimated effect for clean rollout, observational naive, observational adjusted, and aggregate cohort model
- graph: price increase share vs churn rate by cohort-month

## Follow-Up Question

Should the final article's price/churn example use the clean randomized rollout as the main story, or should it lead with the observational biased example and then show how adjustment improves it?
