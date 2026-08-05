# Experiment Walkthrough

This document is the consolidated record of what we did, which graph each experiment used, what metric was estimated, and how to interpret the results.

The short version:

```text
The California experiments do not prove that schools do not matter.
They show that, in aggregate California SAT data, charter status is a weak and unstable proxy once FRPM, participation, geography, and school-directory context are considered.

The synthetic experiment shows why this distinction matters: a weak aggregate charter effect can coexist with real student-level school mechanisms when the observed label is not the actual mechanism.
```

## 1. Data Preparation

### California Data

Files:

- `data/california_schools/satscores.jsonl`
- `data/california_schools/schools.jsonl`
- `data/california_schools/frpm.jsonl`

Important preparation:

- keep school-level SAT rows only: `rtype == "S"`
- drop rows without complete SAT section averages
- require nonzero grade 12 enrollment and nonzero SAT test takers
- normalize SAT `cds` with `.str.zfill(14)` before joining to `schools.CDSCode` and `frpm.CDSCode`

Final joined California analysis table:

- `1,250` school rows
- `211` charter rows
- `1,039` non-charter rows
- mean `math_sat`: `481.2`
- mean `pct_frpm`: `0.559`
- median `k12_enrollment`: `1,460`

Core limitation:

```text
The data are school-level aggregates, not student-level records.
```

That one fact controls the interpretation of every California result.

### Synthetic Data

Generated files:

- `data/synthetic_school/students.jsonl`
- `data/synthetic_school/schools.jsonl`
- `data/synthetic_school/school_aggregates.jsonl`

Output summaries:

- `data/outputs/synthetic_school/model_results.md`
- `data/outputs/synthetic_school/true_effect_summary.json`

Synthetic table sizes:

- `120` schools
- `39,174` students
- `19,451` SAT takers
- SAT-taking rate: `0.497`

The synthetic data are not meant to be realistic in every detail. They are a controlled world where the true school mechanisms are known.

## 2. Metrics Used

Scripts:

- `poetry run sat-causality-baseline`: original DoWhy baseline and toy proxy models
- `poetry run sat-causality-meetup-experiments`: California observed-variable graph sensitivity
- `poetry run sat-causality-synthetic-school`: synthetic student-level and aggregate diagnostics

Libraries:

- DoWhy is used for the original causal-graph baseline and for graph-identified linear-regression estimates in the meetup experiment table.
- Statsmodels OLS with HC3 robust standard errors is used for transparent coefficient diagnostics and graph-sensitivity comparisons.
- The synthetic experiment uses OLS/HC3 diagnostics because the goal is to compare estimates against a known data-generating process, not to claim a new real-world causal result.

### DoWhy Estimate

The original baseline experiments use DoWhy with a supplied graph. DoWhy:

1. accepts the causal graph,
2. identifies an estimand under that graph,
3. estimates the effect with linear regression,
4. optionally runs refuters.

The key output is the estimated effect of the treatment on the outcome under the graph assumptions.

### OLS/HC3 Diagnostics

The graph-sensitivity and synthetic result tables also report direct OLS coefficients with HC3 robust standard errors.

Columns:

- `estimate`: adjusted coefficient for the treatment
- `standard_error`: robust uncertainty estimate for that coefficient
- `p_value`: statistical compatibility with a zero coefficient under the fitted model
- `r_squared`: share of outcome variance explained by the fitted regression

These are diagnostics, not automatic causal proof. Their value is in comparing how the treatment coefficient moves when the graph and observed proxy set change.

## 3. Toy Proxy DoWhy Models

These were the first exploratory models. They are useful for learning DoWhy mechanics, but they are not the meetup baseline and should not be used as evidence for or against school effects.

### Model 1: Large School -> SAT Total

Graph:

```text
large_school -> test_taker_rate
test_taker_rate -> sat_total
large_school -> sat_total
```

Treatment:

```text
large_school
```

Outcome:

```text
sat_total
```

Metric:

```text
DoWhy linear-regression effect estimate
```

Result:

```text
large_school effect on sat_total: about +80.12 SAT points
```

Interpretation:

Under this simple graph, larger schools have higher combined SAT averages. This does not prove school size causes higher SAT scores. Large and small schools differ in location, student composition, district context, course access, and SAT-taking selection.

Conclusion:

```text
Toy model only. Not evidence that school size causes SAT performance.
```

### Model 2: High Participation -> SAT Total

Graph:

```text
large_school -> high_participation
large_school -> sat_total
high_participation -> sat_total
```

Treatment:

```text
high_participation
```

Outcome:

```text
sat_total
```

Result:

```text
high_participation effect on sat_total: about +60.79 SAT points
```

Interpretation:

This is especially vulnerable to selection. A school's SAT average depends on who takes the SAT. High participation can mean broader test-taking, not better instruction.

Conclusion:

```text
Useful for showing the participation problem. Not a serious causal estimate.
```

### Model 3: High Participation -> High GE1500 Share

Graph:

```text
large_school -> high_participation
large_school -> high_ge1500_share
high_participation -> high_ge1500_share
```

Treatment:

```text
high_participation
```

Outcome:

```text
high_ge1500_share
```

Result:

```text
high_participation effect on high_ge1500_share: about +0.128
```

Interpretation:

The outcome is binary, so this is not comparable to SAT points. It still has the same selection problem: the high-score share is calculated among test takers, not all students.

Conclusion:

```text
Toy model only. It demonstrates proxy risk and selection risk.
```

## 4. Recreated Meetup Baseline

This is the serious real-data baseline because it is closest to the reported meetup claim.

Graph:

```text
charter -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
k12_enrollment -> charter
k12_enrollment -> math_sat
```

Treatment:

```text
charter
```

Outcome:

```text
math_sat
```

Controls/backdoor variables:

```text
pct_frpm
k12_enrollment
```

Metric:

```text
DoWhy linear-regression effect estimate and OLS/HC3 diagnostic coefficient
```

Result:

```text
charter effect on math_sat: about -8.83 points
```

Interpretation:

The narrow interpretation is:

```text
In this aggregate dataset, under a graph that adjusts only for FRPM share and K-12 enrollment, charter status is associated with about -8.83 average math SAT points.
```

What this does not mean:

- it does not mean school does not matter
- it does not mean charter schools are bad
- it does not mean every individual student would score the same anywhere
- it does not estimate teacher quality, peer effects, curriculum, school culture, or student-school fit

Graph concern:

The graph treats `pct_frpm` and `k12_enrollment` as pre-treatment confounders. That may be partly reasonable, but it is not guaranteed. Charter status may also affect applicant composition, retention, enrollment, or the observed FRPM mix. If a control is partly downstream of the treatment, controlling for it can change the estimand.

Conclusion:

```text
The meetup-style graph is reproducible, but it only supports a narrow aggregate charter/SAT statement.
```

## 5. California Graph-Sensitivity Experiments

These experiments ask:

```text
How stable is the charter coefficient when we change plausible observed-variable graphs?
```

They still cannot answer whether a particular school helps a particular student. They only show how fragile or stable the aggregate charter estimate is under different observed proxy sets.

### Experiment 1: Log Enrollment Baseline

Graph:

```text
charter -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
log_k12_enrollment -> charter
log_k12_enrollment -> math_sat
```

Treatment:

```text
charter
```

Outcome:

```text
math_sat
```

Result:

```text
OLS/HC3 charter estimate: -7.18 math points
R2: 0.652
```

Interpretation:

Changing raw enrollment to log enrollment does not materially change the basic result. Charter remains small in SAT-point terms compared with the overall school-average variation.

### Experiment 2: Participation-Aware Model

Graph:

```text
charter -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
log_k12_enrollment -> charter
log_k12_enrollment -> math_sat
charter -> test_taker_rate
pct_frpm -> test_taker_rate
test_taker_rate -> math_sat
```

Treatment:

```text
charter
```

Outcome:

```text
math_sat
```

Result:

```text
OLS/HC3 charter estimate: -11.09 math points
R2: 0.660
```

Interpretation:

SAT participation matters because the outcome is an average among SAT takers. But participation is not automatically a clean control. Depending on the causal story, it can be a mediator, selection variable, or collider.

Conclusion:

```text
Making participation visible improves the story, but it does not solve causal identification.
```

### Experiment 3: County FRPM Environment Proxy

Graph:

```text
county_frpm_mean -> pct_frpm
county_frpm_mean -> charter
county_frpm_mean -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
log_k12_enrollment -> math_sat
test_taker_rate -> math_sat
charter -> math_sat
```

Treatment:

```text
charter
```

Outcome:

```text
math_sat
```

Result:

```text
OLS/HC3 charter estimate: -10.11 math points
R2: 0.673
```

Interpretation:

County context improves fit. It approximates broader environment, but it is still a crude proxy. It does not observe family background, prior achievement, teacher quality, or curriculum.

### Experiment 3b: County Fixed Effects

Model:

```text
math_sat ~ charter + pct_frpm + log_k12_enrollment + test_taker_rate + county fixed effects
```

Treatment:

```text
charter
```

Outcome:

```text
math_sat
```

Result:

```text
OLS/HC3 charter estimate: -8.82 math points
R2: 0.711
```

Interpretation:

County fixed effects absorb broad county-level differences and improve model fit. The charter coefficient remains small. This is still observational and aggregate.

### Experiment 4: School-Factor Proxy Block

Graph idea:

```text
charter -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
test_taker_rate -> math_sat
pct_frpm -> school_directory_proxies
charter -> school_directory_proxies
school_directory_proxies -> math_sat
```

Proxy block:

```text
magnet
nontraditional
k12_school
virtual_p
virtual_f
direct_funded_charter
log_k12_enrollment
```

Treatment:

```text
charter
```

Outcome:

```text
math_sat
```

Result:

```text
OLS/HC3 charter estimate: -0.01 math points
R2: 0.662
```

Interpretation:

Once weak school-directory proxies are represented separately, almost no stable charter-specific signal remains in this OLS diagnostic. This does not prove the proxy-block graph is correct. It shows that the simple charter estimate may be absorbing a mixture of school type, funding/operation, enrollment structure, participation, geography, and composition.

### Experiment 5: Background Proxy Model

Graph idea:

```text
county_frpm_mean -> pct_frpm
county_frpm_mean -> charter
county_frpm_mean -> math_sat
county_frpm_mean -> school_directory_proxies
pct_frpm -> charter
pct_frpm -> math_sat
charter -> math_sat
test_taker_rate -> math_sat
pct_frpm -> school_directory_proxies
charter -> school_directory_proxies
school_directory_proxies -> math_sat
```

Important missing node:

```text
prior achievement remains unobserved
```

Treatment:

```text
charter
```

Outcome:

```text
math_sat
```

Result:

```text
OLS/HC3 charter estimate: +2.09 math points
R2: 0.675
```

Interpretation:

This is the clearest fragility result. A richer observed proxy set moves the charter coefficient near zero and changes its sign. The graph is still incomplete, but the broad claim "school does not matter" is even less defensible because the treatment proxy is not stable.

## 6. Outcome Sensitivity

We repeated the main graph variants for:

- `math_sat`
- `sat_total`
- `ge1500_share`

Main `sat_total` results:

| model | charter estimate | interpretation |
| --- | ---: | --- |
| baseline log enrollment | `-2.18` total points | near zero |
| participation-aware | `-7.50` total points | still small relative to total SAT scale |
| county FRPM environment | `-5.23` total points | still small |
| county fixed effects | `-1.08` total points | near zero |
| school-factor proxy block | `+20.06` total points | sign changes under proxy block |

Main `ge1500_share` results:

| model | charter estimate | interpretation |
| --- | ---: | --- |
| baseline log enrollment | `+0.003` | near zero |
| participation-aware | `-0.004` | near zero |
| county FRPM environment | `-0.0005` | near zero |
| county fixed effects | `+0.0048` | near zero |
| school-factor proxy block | `+0.036` | modest, not stable enough for a broad claim |

Conclusion:

```text
The weak/unstable charter pattern is not limited to math SAT. It appears across total SAT and high-score share diagnostics too.
```

## 7. Poverty/FRPM Pattern

Across the California models, `pct_frpm` dominates the real-data association.

In the `math_sat` OLS diagnostics, the `pct_frpm` coefficient is roughly:

```text
-170 to -190 math SAT points across the full 0 to 1 FRPM range
```

That is roughly:

```text
-17 to -19 math SAT points per 10 percentage points of FRPM
```

For `sat_total`, the `pct_frpm` coefficient is roughly:

```text
-520 to -560 total SAT points across the full 0 to 1 FRPM range
```

Interpretation:

Schools serving poorer populations have lower average SAT scores in this dataset. This is useful, but it must be phrased carefully. The dataset cannot tell us which mechanism is responsible.

Plausible mechanisms include:

- prior academic preparation
- parental education
- tutoring access
- course availability
- SAT participation selection
- housing geography
- school funding
- teacher stability
- peer composition
- stress and work obligations
- language background
- local opportunity

Conclusion:

```text
FRPM is a strong aggregate composition/context signal. It is not a direct measurement of individual ability, school quality, or the exact mechanism by which scores differ.
```

## 8. Synthetic School Experiment

The synthetic experiment creates student-level data where the true school mechanisms are known, then aggregates the data to show how the aggregate graph can miss those mechanisms.

Synthetic hidden process:

```text
student_ses -> prior_achievement
student_ses -> tutoring
student_ses -> school_choice
prior_achievement -> school_choice
prior_achievement -> sat_score
motivation -> tutoring
motivation -> sat_score
tutoring -> sat_score
school_choice -> school
school -> school_factors
school -> student_school_fit
school_factors -> sat_score
student_school_fit -> sat_score
```

Known true coefficients:

```text
school_factors -> sat_score: 38.50 SAT-like points
student_school_fit -> sat_score: 27.50 SAT-like points
```

True school-effect distribution:

```text
mean: -31.13 points
p10/p50/p90: -92.38, -30.77, +31.06 points
positive school-effect share: 0.260
near-zero share, abs < 10 points: 0.144
```

Important generated correlations:

```text
corr(charter, school_quality): -0.057
corr(frpm_proxy, avg_sat): -0.770
corr(school_quality_proxy, avg_sat): +0.784
```

This means the synthetic data intentionally make `charter` a weak label, while school mechanisms and socioeconomic composition matter.

### Synthetic Aggregate Model 1: Naive Charter

Model:

```text
avg_sat ~ charter + frpm_proxy + log_enrollment
```

Treatment:

```text
charter
```

Outcome:

```text
avg_sat
```

Result:

```text
charter estimate: -3.32 points
R2: 0.594
```

Interpretation:

The aggregate charter effect is small even though true school mechanisms exist in the data-generating process.

### Synthetic Aggregate Model 2: Participation-Aware

Model:

```text
avg_sat ~ charter + frpm_proxy + log_enrollment + sat_participation_rate
```

Result:

```text
charter estimate: -9.27 points
R2: 0.652
```

Interpretation:

Participation improves fit, but the charter label still does not recover the real school mechanisms.

### Synthetic Aggregate Model 3: Hidden Background Averages

Model:

```text
avg_sat ~ charter
        + avg_student_ses
        + avg_prior_achievement
        + avg_tutoring
        + avg_school_fit
        + school_quality_proxy
```

Result:

```text
charter estimate: -4.42 points
R2: 0.876
```

Interpretation:

When normally hidden composition and school-proxy variables are added, the model explains much more of average SAT, but `charter` remains weak. That is exactly the intended lesson: the label is not the mechanism.

### Synthetic Aggregate Model 4: School Quality Proxy

Model:

```text
avg_sat ~ school_quality_proxy
        + charter
        + avg_student_ses
        + avg_prior_achievement
        + avg_tutoring
        + avg_school_fit
```

Treatment:

```text
school_quality_proxy
```

Outcome:

```text
avg_sat
```

Result:

```text
school_quality_proxy estimate: +13.38 points
R2: 0.876
```

Interpretation:

A better proxy for school mechanisms carries signal where the charter label does not. It is still an aggregate model, so it does not answer individual student questions perfectly.

### Synthetic Student-Level Model 1: Charter Label

Model:

```text
sat_score ~ charter
          + student_ses
          + prior_achievement
          + motivation
          + tutoring
```

Result:

```text
charter estimate: -6.72 points
R2: 0.587
```

Interpretation:

Even at student level, the charter label is still a weak proxy because it is not the true mechanism.

### Synthetic Student-Level Model 2: School Factors

Model:

```text
sat_score ~ school_factors
          + student_ses
          + prior_achievement
          + motivation
          + tutoring
          + student_school_fit
```

Result:

```text
school_factors estimate: +38.64 points
true coefficient: +38.50 points
R2: 0.765
```

Interpretation:

The student-level model recovers the true school-factor coefficient because the synthetic data expose the actual mechanism.

### Synthetic Student-Level Model 3: Student-School Fit

Model:

```text
sat_score ~ student_school_fit
          + student_ses
          + prior_achievement
          + motivation
          + tutoring
          + school_factors
```

Result:

```text
student_school_fit estimate: +27.14 points
true coefficient: +27.50 points
R2: 0.765
```

Interpretation:

The student-level model also recovers the heterogeneous fit mechanism. This is the clean demonstration that an aggregate school-label estimate can miss meaningful individual or conditional effects.

Synthetic conclusion:

```text
The aggregate charter effect can be close to zero even when school mechanisms truly affect students.
```

## 9. What The Graphs Teach

The graphs are not decoration. Each graph defines a different causal question.

### Treatment Mismatch

`charter` is not the same as:

- school identity
- school quality
- teacher quality
- curriculum
- peer environment
- student-school fit

So even a well-estimated `charter -> math_sat` effect would not settle whether schools matter.

### Outcome Mismatch

The California outcome is:

```text
average SAT among school SAT takers
```

It is not:

```text
individual student SAT potential outcome under school A vs school B
```

### Data-Level Mismatch

The California data are school-level aggregates. They do not contain:

- prior student achievement
- individual family background
- individual tutoring
- individual SAT scores
- teacher quality
- curriculum
- peer-level variables
- student-school fit

The synthetic experiment shows why those missing variables matter.

### Control Direction Mismatch

The baseline graph treats `pct_frpm` and `k12_enrollment` as prior confounders. But in real school systems, observed composition and enrollment can also be affected by school type, admissions, retention, geography, and family choice.

Controls are not neutral. Whether a variable is a confounder, mediator, collider, or proxy changes the estimand.

## 10. Final Conclusion

The strongest defensible conclusion from all experiments is:

```text
In the California aggregate data, FRPM/poverty composition and SAT participation/context are strongly associated with average SAT outcomes. Charter status has little stable charter-specific signal once plausible observed proxy sets are added. Therefore the meetup-style result should be read narrowly as an aggregate charter/SAT estimate under a simplified graph, not as proof that school does not affect SAT results.
```

The synthetic experiment adds the general lesson:

```text
A weak average effect for a coarse label can coexist with real student-level mechanisms. The causal estimand has to match the decision question.
```

For the article, the safe framing is:

```text
DoWhy did not prove that school does not matter.
It helped expose what the graph actually assumed.
The data and graph were too weak for the broad conclusion.
```
