# Synthetic School Experiment Results

Synthetic data with known student-level school mechanisms, then aggregate school-level diagnostics.

## True Effect Summary

- schools: `120`
- students: `39174`
- SAT takers: `19451`
- SAT taker rate: `0.497`
- mean SAT score among test takers: `521.6`
- true `school_factors` coefficient: `38.50` points
- true `student_school_fit` coefficient: `27.50` points
- true school-effect component mean: `-31.13` points
- true school-effect component p10/p50/p90: `-92.38`, `-30.77`, `31.06` points
- share positive school effect: `0.260`
- share near zero, abs < 10 points: `0.144`
- corr(charter, school_quality): `-0.057`
- corr(frpm_proxy, avg_sat): `-0.770`

## Model Results

| model_name | level | method | outcome | treatment | n_rows | estimate | standard_error | p_value | r_squared | covariates | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| aggregate_naive_charter_avg_sat | school | ols_hc3 | avg_sat | charter | 120 | -3.3247 | 7.79733 | 0.669824 | 0.594158 | frpm_proxy, log_enrollment | Meetup-style aggregate charter model with weak school-level controls. |
| aggregate_participation_charter_avg_sat | school | ols_hc3 | avg_sat | charter | 120 | -9.26541 | 7.4722 | 0.214981 | 0.652202 | frpm_proxy, log_enrollment, sat_participation_rate | Aggregate sensitivity model that exposes SAT participation selection. |
| aggregate_background_charter_avg_sat | school | ols_hc3 | avg_sat | charter | 120 | -4.42393 | 4.57867 | 0.333942 | 0.876233 | avg_student_ses, avg_prior_achievement, avg_tutoring, avg_school_fit, school_quality_proxy | Aggregate model with normally hidden school-level background averages. |
| aggregate_background_quality_proxy_avg_sat | school | ols_hc3 | avg_sat | school_quality_proxy | 120 | 13.3825 | 2.27824 | 4.25248e-09 | 0.876233 | charter, avg_student_ses, avg_prior_achievement, avg_tutoring, avg_school_fit | Aggregate model estimating a weak proxy for school mechanisms, not charter label. |
| student_charter_sat_score | student | ols_hc3 | sat_score | charter | 19451 | -6.72204 | 0.955637 | 2.00559e-12 | 0.58726 | student_ses, prior_achievement, motivation, tutoring | Student-level model showing that charter label remains a weak proxy. |
| student_school_factors_sat_score | student | ols_hc3 | sat_score | school_factors | 19451 | 38.6398 | 0.388764 | 0 | 0.764787 | student_ses, prior_achievement, motivation, tutoring, student_school_fit | Student-level model targeting the true school mechanism block. |
| student_school_fit_sat_score | student | ols_hc3 | sat_score | student_school_fit | 19451 | 27.1397 | 0.423814 | 0 | 0.764787 | student_ses, prior_achievement, motivation, tutoring, school_factors | Student-level model targeting heterogeneous student-school fit. |

Read the charter rows as aggregate label diagnostics. The student-level mechanism rows are closer to the synthetic ground truth because they observe variables hidden from the California aggregate dataset.
