# Synthetic Price Churn Results

Synthetic subscription data with known `price -> churn` effect, analyzed at customer-month and cohort-month levels.

## True Effect Summary

- customers: `20000`
- customer-month rows: `240000`
- cohort-month rows: `648`
- price increase: `0.15`
- clean rollout true individual ATE for 15pp price increase: `0.0243` churn-probability points
- observational true individual ATE for 15pp price increase: `0.0243` churn-probability points
- corr(clean assignment, baseline churn risk): `-0.038`
- corr(observational assignment, baseline churn risk): `0.356`

## Model Results

| model_name | assignment_type | level | outcome | treatment | n_rows | estimate_for_15pp_price_increase | standard_error_for_15pp | p_value | r_squared |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| naive_individual_churn_clean | clean_rollout | customer_month | churn_next_month | price_increase_pct | 60000 | 0.0181576 | 0.00293856 | 6.44756e-10 | 0.000642918 |
| adjusted_individual_churn_clean | clean_rollout | customer_month | churn_next_month | price_increase_pct | 60000 | 0.024442 | 0.00284506 | 8.62039e-18 | 0.0750809 |
| aggregate_churn_clean | clean_rollout | cohort_month | churn_rate | avg_price_increase_pct | 216 | 0.0246654 | 0.00465175 | 1.14294e-07 | 0.890054 |
| naive_individual_churn_observational | observational | customer_month | churn_next_month | price_increase_pct | 60000 | 0.10945 | 0.00293295 | 8.607e-305 | 0.022867 |
| adjusted_individual_churn_observational | observational | customer_month | churn_next_month | price_increase_pct | 60000 | 0.050126 | 0.00298713 | 3.38003e-63 | 0.0872631 |
| aggregate_churn_observational | observational | cohort_month | churn_rate | avg_price_increase_pct | 216 | 0.037136 | 0.00551116 | 1.60221e-11 | 0.895298 |
| aggregate_revenue_observational | observational | cohort_month | revenue_per_starting_customer | avg_price_increase_pct | 216 | 54.349 | 3.84729 | 2.60537e-45 | 0.833227 |

## Revenue Diagnostics

| assignment_type | treated_share | treated_churn_rate | control_churn_rate | extra_churn_rate | retained_revenue_per_customer_treated | retained_revenue_per_customer_control |
| --- | --- | --- | --- | --- | --- | --- |
| clean_rollout | 0.445733 | 0.158914 | 0.140757 | 0.0181576 | 62.3395 | 48.675 |
| observational | 0.493017 | 0.210439 | 0.10099 | 0.10945 | 46.3469 | 61.0292 |

Read the aggregate churn rows as the final-chapter business estimand. The individual rows are useful diagnostics, but the pricing decision can legitimately target population churn and retained revenue.
