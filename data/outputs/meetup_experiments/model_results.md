# Meetup Baseline Experiment Results

These are graph-sensitivity diagnostics on aggregate California school data.
The treatment is `charter`, not school identity or school quality. Outcomes are school averages among SAT test takers.

## Main Conclusion

The original meetup-style baseline is reproducible, but it should be read narrowly. The strongest empirical pattern is that `pct_frpm` and participation/context controls matter a lot, while `charter` itself is unstable once model assumptions change.

In the `math_sat` OLS/HC3 diagnostics, the simple charter coefficient is negative under the baseline and participation/environment variants. But when weak school-directory proxy blocks are added, the adjusted charter coefficient moves close to zero or changes sign: `school_factor_proxy_block_math_sat` is about `-0.01`, and `background_proxy_model_math_sat` is about `+2.09`.

That movement does not prove the proxy-block models are correct. It means the charter estimate is absorbing some mixture of school type, funding/operation, enrollment shape, participation, geography, and student composition in the simpler models. Once those observed proxies are represented separately, little stable charter-specific signal remains in the OLS diagnostics.

| model_name | method | outcome | treatment | n_rows | estimate | standard_error | p_value | r_squared | included_proxy_blocks | graph_notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline_k12_enrollment_math_sat | ols_hc3 | math_sat | charter | 1250 | -8.82952 | 3.37501 | 0.00889277 | 0.648549 | frpm, raw_enrollment | Original recreated meetup baseline with raw K-12 enrollment. |
| baseline_k12_enrollment_math_sat | dowhy_linear_regression | math_sat | charter | 1250 | -8.82952 |  |  |  | frpm, raw_enrollment | Original recreated meetup baseline with raw K-12 enrollment. |
| baseline_log_enrollment_math_sat | ols_hc3 | math_sat | charter | 1250 | -7.17513 | 3.49756 | 0.0402214 | 0.651653 | frpm, log_enrollment | Experiment 1: baseline with log-transformed K-12 enrollment. |
| baseline_log_enrollment_math_sat | dowhy_linear_regression | math_sat | charter | 1250 | -7.17513 |  |  |  | frpm, log_enrollment | Experiment 1: baseline with log-transformed K-12 enrollment. |
| participation_aware_math_sat | ols_hc3 | math_sat | charter | 1250 | -11.0881 | 3.53351 | 0.00170106 | 0.660022 | frpm, log_enrollment, sat_participation | Experiment 2: adds SAT participation. Participation may be a mediator, collider, or selection proxy depending on the causal story. |
| participation_aware_math_sat | dowhy_linear_regression | math_sat | charter | 1250 | -7.17513 |  |  |  | frpm, log_enrollment, sat_participation | Experiment 2: adds SAT participation. Participation may be a mediator, collider, or selection proxy depending on the causal story. |
| environment_county_frpm_mean_math_sat | ols_hc3 | math_sat | charter | 1250 | -10.1053 | 3.45818 | 0.0034763 | 0.672729 | frpm, log_enrollment, sat_participation, environment | Experiment 3: county FRPM mean as a weak environment SES proxy. |
| environment_county_frpm_mean_math_sat | dowhy_linear_regression | math_sat | charter | 1250 | -13.1275 |  |  |  | frpm, log_enrollment, sat_participation, environment | Experiment 3: county FRPM mean as a weak environment SES proxy. |
| environment_county_fixed_effects_math_sat | ols_hc3 | math_sat | charter | 1244 | -8.81512 | 3.52429 | 0.0123757 | 0.711393 | frpm, log_enrollment, sat_participation, county_fixed_effects | Experiment 3b: county fixed effects. OLS-only diagnostic. |
| school_factor_proxy_block_math_sat | ols_hc3 | math_sat | charter | 1250 | -0.0137538 | 7.25579 | 0.998488 | 0.661734 | frpm, sat_participation, school_factor_proxy_block | Experiment 4: weak observable school directory proxy block. This does not measure true school quality. |
| school_factor_proxy_block_math_sat | dowhy_linear_regression | math_sat | charter | 1250 | -18.3221 |  |  |  | frpm, sat_participation, school_factor_proxy_block | Experiment 4: weak observable school directory proxy block. This does not measure true school quality. |
| background_proxy_model_math_sat | ols_hc3 | math_sat | charter | 1250 | 2.09281 | 7.08803 | 0.767795 | 0.674597 | frpm, environment, sat_participation, school_factor_proxy_block, missing_prior_ability | Experiment 5: background proxy model. Prior ability remains unobserved. |
| background_proxy_model_math_sat | dowhy_linear_regression | math_sat | charter | 1250 | -17.6972 |  |  |  | frpm, environment, sat_participation, school_factor_proxy_block, missing_prior_ability | Experiment 5: background proxy model. Prior ability remains unobserved. |
| baseline_log_enrollment_sat_total | ols_hc3 | sat_total | charter | 1250 | -2.18065 | 9.02236 | 0.809017 | 0.706756 | frpm, log_enrollment | Experiment 6: baseline outcome sensitivity for sat_total. |
| baseline_log_enrollment_sat_total | dowhy_linear_regression | sat_total | charter | 1250 | -2.18065 |  |  |  | frpm, log_enrollment | Experiment 6: baseline outcome sensitivity for sat_total. |
| participation_aware_sat_total | ols_hc3 | sat_total | charter | 1250 | -7.5033 | 9.39925 | 0.424704 | 0.708757 | frpm, log_enrollment, sat_participation | Experiment 6: outcome sensitivity for sat_total. |
| participation_aware_sat_total | dowhy_linear_regression | sat_total | charter | 1250 | -2.18065 |  |  |  | frpm, log_enrollment, sat_participation | Experiment 6: outcome sensitivity for sat_total. |
| environment_county_frpm_mean_sat_total | ols_hc3 | sat_total | charter | 1250 | -5.23305 | 9.25931 | 0.571961 | 0.717519 | frpm, log_enrollment, sat_participation, environment | Experiment 6: county-FRPM environment sensitivity for sat_total. |
| environment_county_frpm_mean_sat_total | dowhy_linear_regression | sat_total | charter | 1250 | -5.42008 |  |  |  | frpm, log_enrollment, sat_participation, environment | Experiment 6: county-FRPM environment sensitivity for sat_total. |
| county_fixed_effects_sat_total | ols_hc3 | sat_total | charter | 1244 | -1.08482 | 9.52657 | 0.909338 | 0.747055 | frpm, log_enrollment, sat_participation, county_fixed_effects | Experiment 6: outcome sensitivity for sat_total with county fixed effects. |
| school_factor_proxy_block_sat_total | ols_hc3 | sat_total | charter | 1250 | 20.0643 | 19.2922 | 0.298331 | 0.710769 | frpm, sat_participation, school_factor_proxy_block | Experiment 6: weak school-directory proxy sensitivity for sat_total. |
| school_factor_proxy_block_sat_total | dowhy_linear_regression | sat_total | charter | 1250 | -19.5206 |  |  |  | frpm, sat_participation, school_factor_proxy_block | Experiment 6: weak school-directory proxy sensitivity for sat_total. |
| baseline_log_enrollment_ge1500_share | ols_hc3 | ge1500_share | charter | 1250 | 0.00306118 | 0.0118619 | 0.796354 | 0.72162 | frpm, log_enrollment | Experiment 6: baseline outcome sensitivity for ge1500_share. |
| baseline_log_enrollment_ge1500_share | dowhy_linear_regression | ge1500_share | charter | 1250 | 0.00306118 |  |  |  | frpm, log_enrollment | Experiment 6: baseline outcome sensitivity for ge1500_share. |
| participation_aware_ge1500_share | ols_hc3 | ge1500_share | charter | 1250 | -0.00361782 | 0.0123224 | 0.769066 | 0.723507 | frpm, log_enrollment, sat_participation | Experiment 6: outcome sensitivity for ge1500_share. |
| participation_aware_ge1500_share | dowhy_linear_regression | ge1500_share | charter | 1250 | 0.00306118 |  |  |  | frpm, log_enrollment, sat_participation | Experiment 6: outcome sensitivity for ge1500_share. |
| environment_county_frpm_mean_ge1500_share | ols_hc3 | ge1500_share | charter | 1250 | -0.000452921 | 0.0121421 | 0.970245 | 0.733705 | frpm, log_enrollment, sat_participation, environment | Experiment 6: county-FRPM environment sensitivity for ge1500_share. |
| environment_county_frpm_mean_ge1500_share | dowhy_linear_regression | ge1500_share | charter | 1250 | 0.00449277 |  |  |  | frpm, log_enrollment, sat_participation, environment | Experiment 6: county-FRPM environment sensitivity for ge1500_share. |
| county_fixed_effects_ge1500_share | ols_hc3 | ge1500_share | charter | 1244 | 0.0048387 | 0.0124447 | 0.697411 | 0.765556 | frpm, log_enrollment, sat_participation, county_fixed_effects | Experiment 6: outcome sensitivity for ge1500_share with county fixed effects. |
| school_factor_proxy_block_ge1500_share | ols_hc3 | ge1500_share | charter | 1250 | 0.0364662 | 0.0255282 | 0.153159 | 0.726878 | frpm, sat_participation, school_factor_proxy_block | Experiment 6: weak school-directory proxy sensitivity for ge1500_share. |
| school_factor_proxy_block_ge1500_share | dowhy_linear_regression | ge1500_share | charter | 1250 | -0.0106265 |  |  |  | frpm, sat_participation, school_factor_proxy_block | Experiment 6: weak school-directory proxy sensitivity for ge1500_share. |

Interpretation guardrails:

- `pct_frpm` is a crude SES/composition proxy.
- The school-factor proxy block is weak and incomplete.
- Prior ability, tutoring, motivation, family background, and individual SAT scores remain missing.
- DoWhy rows report graph-identified linear-regression estimates; OLS rows report direct covariate-adjusted HC3 diagnostics. These can differ when a variable is downstream of `charter`.
- A small or unstable estimate does not prove that schools do not affect individual students.
