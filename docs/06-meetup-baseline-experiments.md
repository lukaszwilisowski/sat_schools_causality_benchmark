# Meetup Baseline Experiments

This is a handoff plan for the next agent.

Goal:

```text
Use the original California aggregate dataset to test how fragile the meetup-style charter/SAT estimate is under plausible observed-variable graph changes.
```

This is not a plan to prove whether schools affect individual students. The data are school-level aggregates. The experiments should show what the original dataset can and cannot support.

## Data

Use:

```text
data/california_schools/
```

Files:

- `satscores.jsonl`
- `schools.jsonl`
- `frpm.jsonl`
- `schema_summary.json`

The current loader in `src/sat_causality_benchmark/baseline.py` already joins these files and produces 1,250 complete school-level rows.

Important join detail:

```python
sat_schools["CDSCode"] = sat_schools["cds"].astype(str).str.zfill(14)
```

Keep that normalization. SAT `cds` can miss a leading zero.

## Current Baseline

The recreated meetup-style graph is:

```text
charter -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
k12_enrollment -> charter
k12_enrollment -> math_sat
```

Current local estimate:

```text
charter effect on math_sat: about -8.83 points
```

This is the reference point. New experiments should compare against it.

## Updated Conceptual Mapping

The synthetic doc now uses:

```text
student_ses
school_environment_ses
avg_student_ses
school_factors
school_factors_proxy
```

The California dataset cannot observe these directly. Use the following proxy map:

| Concept | California proxy | Strength |
| --- | --- | --- |
| `avg_student_ses` | `pct_frpm` or free/FRPM shares | medium, crude |
| `school_environment_ses` | county/district/city, county FRPM mean, district FRPM mean, latitude/longitude | weak to medium |
| `school_factors_proxy` | `charter`, `Magnet`, `Virtual`, `EdOpsName`, `SOCType`, `EILName`, `DOCType`, `FundingType`, enrollment | weak |
| SAT participation selection | `test_taker_rate`, `sat_test_takers`, `grade12_enrollment` | medium |
| outcome | `math_sat`, `sat_total`, `ge1500_share` | observed aggregate |

Do not claim these proxies measure true school quality, teacher quality, peer quality, or individual student SES.

## Variables To Derive

Add these derived columns to the joined dataset:

```text
sat_total = reading_sat + math_sat + writing_sat
test_taker_rate = sat_test_takers / grade12_enrollment
ge1500_share = NumGE1500 / sat_test_takers
log_k12_enrollment = log1p(k12_enrollment)
magnet = Magnet
nontraditional = EdOpsName != "Traditional"
k12_school = EILName != "High School"
virtual_p = Virtual == "P"
virtual_f = Virtual == "F"
county_frpm_mean = mean pct_frpm by County
district_frpm_mean = mean pct_frpm by District
```

Optional:

```text
county_fixed_effects = C(County)
district_fixed_effects = C(District)
```

Use district fixed effects cautiously. There are many districts relative to 1,250 rows.

## Experiment Set

### Experiment 1: Reproduce Baseline

Graph:

```text
charter -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
log_k12_enrollment -> charter
log_k12_enrollment -> math_sat
```

Purpose:

Confirm the starting estimate using the current cleaned dataset.

Compare with the existing `k12_enrollment` version.

### Experiment 2: Participation-Aware Baseline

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

Purpose:

Test whether the charter estimate moves after making SAT participation visible.

Interpretation warning:

`test_taker_rate` may be a mediator, collider, or selection proxy depending on the causal story. Do not present this as automatically "better"; present it as a graph sensitivity check.

### Experiment 3: Environment Proxy

Graph:

```text
county_frpm_mean -> pct_frpm
county_frpm_mean -> charter
county_frpm_mean -> school_factors_proxy
school_factors_proxy -> math_sat
pct_frpm -> math_sat
charter -> math_sat
log_k12_enrollment -> math_sat
test_taker_rate -> math_sat
```

Use `county_frpm_mean` first. Then try county fixed effects:

```text
C(County)
```

Purpose:

Approximate `school_environment_ses`.

### Experiment 4: School-Factors Proxy Block

Graph:

```text
charter -> math_sat
charter -> school_factors_proxy
school_factors_proxy -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
pct_frpm -> school_factors_proxy
test_taker_rate -> math_sat
```

Observed proxy block:

```text
magnet
nontraditional
k12_school
virtual_p
virtual_f
log_k12_enrollment
```

Purpose:

Check whether weak observable school-factor proxies change the charter estimate.

Important:

This does not measure true `school_factors`. It only tests whether the limited directory variables explain any additional variation.

### Experiment 5: Background Proxy Model

Graph:

```text
school_environment_ses -> avg_student_ses
school_environment_ses -> charter
school_environment_ses -> school_factors_proxy
avg_student_ses -> avg_prior_ability_proxy
avg_student_ses -> charter
avg_student_ses -> math_sat
school_factors_proxy -> math_sat
charter -> math_sat
```

Available implementation:

```text
school_environment_ses proxy = county_frpm_mean or C(County)
avg_student_ses proxy = pct_frpm
avg_prior_ability_proxy = not observed
school_factors_proxy = observable school-type block
```

Because `avg_prior_ability_proxy` is missing, this experiment should explicitly report:

```text
prior ability remains unobserved
```

Purpose:

Show the limit of the dataset: the graph we want still has a major missing node.

### Experiment 6: Outcome Sensitivity

Repeat the main graph variants for:

```text
math_sat
sat_total
ge1500_share
```

Purpose:

Check whether conclusions are specific to math SAT or also appear for total SAT and high-score share.

## Quick Diagnostic Numbers Already Observed

These are not final results. They are a sanity check from quick HC3 OLS regressions.

For `math_sat`, the charter coefficient moved like this:

```text
baseline:                    -7.18 math points
+ participation:             -11.09
+ school factor proxies:      -9.00
+ environment proxy:          -8.21
+ county fixed effects:       -6.41
```

For `sat_total`, the charter coefficient moved like this:

```text
baseline:                    -2.18 total points
+ participation:              -7.50
+ school factor proxies:      -7.15
+ environment proxy:          -5.26
+ county fixed effects:        1.05
```

Pattern:

- `pct_frpm` dominates every model.
- `test_taker_rate` matters.
- weak school-factor proxies add little.
- county/environment controls improve fit and move estimates.
- none of this validates an individual-level causal claim.

## Main Conclusion From The Full Run

The original meetup-style baseline is reproducible, but it should be read narrowly:

```text
The strongest empirical pattern is that pct_frpm and participation/context controls matter a lot, while charter itself is unstable once model assumptions change.
```

For `math_sat`, the OLS/HC3 charter coefficient is negative under the simpler variants:

```text
raw-enrollment baseline:        -8.83 math points
log-enrollment baseline:        -7.18
participation-aware model:     -11.09
county FRPM environment proxy: -10.11
county fixed effects:           -8.82
```

But the estimate becomes fragile once the model adds weak school-directory proxies:

```text
school-factor proxy block:      -0.01
background proxy model:          2.09
```

This does not mean the proxy-block models are automatically better or more causal. The school-directory variables are still weak proxies for real school factors. They include things like magnet status, nontraditional operation, K-12 vs high-school-only structure, virtual status, direct charter funding, and log enrollment. Those are not teacher quality, peer effects, curriculum, leadership, safety, tutoring, motivation, or prior ability.

The useful interpretation is more cautious:

```text
In the simple models, the charter coefficient may be absorbing a mixture of school type, funding/operation, size, participation, geography, and student composition. Once some of those observed directory/context proxies are represented separately, little stable charter-specific signal remains in the OLS diagnostics.
```

That is why the conclusion should not be "charter does not matter" or "school does not matter." It should be:

```text
This aggregate dataset does not support a broad causal claim about school effects. It shows that the charter/SAT estimate is sensitive to graph and proxy choices, and that SES/composition plus SAT participation/context variables are central to the observed pattern.
```

## Implementation Plan

Create:

```text
src/sat_causality_benchmark/meetup_experiments.py
```

Add a console command:

```text
sat-causality-meetup-experiments
```

The script should:

1. Load the joined school data using `load_joined_school_data`.
2. Derive the proxy columns listed above.
3. Define graph/model specs in one list.
4. Run each model with DoWhy where feasible.
5. Also run plain OLS diagnostics with robust standard errors for easy comparison.
6. Save a machine-readable result table.

Recommended output folder:

```text
data/outputs/meetup_experiments/
```

Recommended files:

```text
model_results.csv
model_results.md
model_graphs/
```

Minimum result columns:

```text
model_name
outcome
treatment
n_rows
estimate
standard_error
p_value
r_squared
included_proxy_blocks
graph_notes
```

## Reporting Rules

Use language like:

```text
Under this aggregate graph and proxy set, the adjusted association/effect estimate is ...
```

Avoid language like:

```text
This proves school does/does not affect SAT.
```

Every result should say:

- the treatment is `charter`, not "school"
- the outcome is a school average among SAT test takers
- `pct_frpm` is a crude SES/composition proxy
- `school_factors_proxy` is weak and incomplete
- prior ability, tutoring, motivation, and individual SAT scores are missing

## Success Criteria

This experiment set succeeds if it shows:

- the original meetup baseline is reproducible
- plausible graph changes can be run on the same data
- the estimate is interpreted as graph-dependent
- participation and SES/composition are visibly important
- the dataset still cannot answer the individual school-choice question

It fails if the writeup turns proxy regression into a stronger causal claim than the data can support.
