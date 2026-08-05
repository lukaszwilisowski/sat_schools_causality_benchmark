# Synthetic School Example

This doc defines the next implementation target:

```text
Build a synthetic student-level dataset where school mechanisms really matter, then aggregate it and show how a simplified school-level graph can miss or distort the known effect.
```

This is not meant to prove the California result is wrong. It is meant to prove that the reasoning pattern is unsafe:

```text
small aggregate charter effect -> school does not matter
```

The article's core distinction is:

```text
Average charter effect can be close to zero while individual or conditional school effects are real.
```

## Why Synthetic Data

The current California dataset is aggregate. It does not contain:

- individual student prior achievement
- individual socioeconomic context
- student motivation or tutoring access
- student-level SAT participation decisions
- individual SAT scores
- school factors such as instruction, peers, resources, culture, course access, teacher stability, and guidance
- student-school fit

Synthetic data lets us create the hidden reality directly. Then we can aggregate it and test whether simplified graphs recover or miss the true effect.

The point is not to claim the synthetic world is realistic in every detail. The point is to create a controlled counterexample where the ground truth is known.

## Core Story

We create a world with students assigned to schools.

Students have:

- socioeconomic context
- prior achievement
- motivation
- tutoring access
- a school-style preference

Schools have:

- school quality
- school style
- peer context
- resources
- college-going culture
- a noisy charter label

SAT score is generated from both student and school mechanisms. A student can benefit more from one school than another because school quality matters and because student-school fit matters.

Then we aggregate to school averages and pretend we only have weak school-level data similar to the California example:

- `charter`
- `avg_sat`
- `frpm_proxy`
- `enrollment`
- `sat_participation_rate`
- weak school-factor proxies

`charter` must be only a noisy school label. It must not be identical to `school_quality`. That is the key demonstration: `charter -> avg_sat` is not the same question as "does school quality affect students?"

Avoid IQ framing in the article. The missing baseline variable should be called `prior_achievement`, `prior_ability`, or `baseline_academic_preparation`.

## True Data-Generating Graphs

Keep two versions of the hidden graph because individual and aggregate questions are not the same.

### Individual-Level Framing

This asks why one student's SAT score changes. `student_ses` is individual. `school_environment_ses` is the broader environment around the school. The environment shapes school-side factors, but it does not directly cause the individual SAT score unless we leave mechanisms unmodeled.

```mermaid
flowchart LR
    school_environment_ses --> school_choice
    school_environment_ses --> school_factors
    school_environment_ses --> college_culture
    student_ses --> prior_achievement
    student_ses --> tutoring
    student_ses --> school_choice
    prior_achievement --> school_choice
    prior_achievement --> sat_score
    motivation --> tutoring
    motivation --> sat_score
    tutoring --> sat_score
    school_choice --> school
    school --> school_factors
    school --> student_school_fit
    school_factors --> sat_score
    student_school_fit --> sat_score
    college_culture --> sat_takes_test
    prior_achievement --> sat_takes_test
    student_ses --> sat_takes_test
```

### Aggregate-Level Framing

This asks why a school's average SAT score changes. Now `avg_student_ses` is a population/composition variable and the target is `avg_sat`.

```mermaid
flowchart LR
    school_environment_ses --> avg_student_ses
    school_environment_ses --> school_factors
    school_environment_ses --> college_culture
    avg_student_ses --> avg_prior_achievement
    avg_student_ses --> avg_tutoring
    avg_student_ses --> sat_participation_rate
    school --> school_factors
    school --> avg_school_fit
    college_culture --> sat_participation_rate
    avg_prior_achievement --> avg_sat
    avg_tutoring --> avg_sat
    sat_participation_rate --> avg_sat
    avg_school_fit --> avg_sat
    school_factors --> avg_sat
```

The observed aggregate graph leaves most of this hidden process out.

## Variables To Simulate

Student-level variables:

- `student_id`
- `school_id`
- `school_choice_score`
- `student_ses`
- `prior_achievement`
- `motivation`
- `tutoring`
- `fit_preference`
- `student_school_fit`
- `sat_takes_test`
- `sat_score`
- `school_effect_component`

School-level variables:

- `school_id`
- `school_quality`
- `school_environment_ses`
- `school_style`
- `peer_context`
- `resources`
- `college_culture`
- `school_factors`
- `charter`
- `location_wealth`
- `enrollment`

Aggregated variables:

- `avg_sat`
- `avg_prior_achievement`
- `avg_student_ses`
- `avg_tutoring`
- `avg_school_fit`
- `sat_participation_rate`
- `enrollment`
- `charter`
- `frpm_proxy`
- `school_quality_proxy`
- `school_environment_ses`

## Variable Meaning

Student-side variables:

- `student_ses`: socioeconomic context for the student.
- `prior_achievement`: baseline academic preparation before SAT.
- `motivation`: student effort/drive not explained by SES.
- `tutoring`: extra preparation outside normal school instruction.
- `fit_preference`: the kind of school style the student matches best.
- `student_school_fit`: match between student preference and school style; useful because the same school can help one student more than another.
- `sat_takes_test`: whether the student takes SAT.
- `sat_score`: observed SAT-like score for test takers.

School-side variables:

- `school_quality`: latent school strength used to generate other school mechanisms.
- `school_environment_ses`: broader socioeconomic context around the school.
- `school_style`: school instructional/cultural style used to compute fit.
- `resources`: school resources.
- `peer_context`: peer environment.
- `college_culture`: pressure/support for SAT-taking and college preparation.
- `school_factors`: combined school mechanism block, including instruction, resources, peer context, course access, counseling, routines, and culture.
- `charter`: noisy school label, intentionally not the same as `school_quality`.

Aggregate variables:

- `avg_sat`: school average SAT among test takers.
- `avg_student_ses`: average enrolled student SES.
- `avg_prior_achievement`: average baseline academic preparation.
- `avg_tutoring`: average extra preparation.
- `avg_school_fit`: average match between students and school style.
- `sat_participation_rate`: share of students taking SAT.
- `frpm_proxy`: synthetic poverty/composition proxy.
- `school_quality_proxy`: weak aggregate proxy for school mechanisms.

## Formula Sketch

Use a deterministic random seed and keep the first version intentionally simple. Tune the coefficients during implementation only if the acceptance checks do not show the intended contrast.

```text
location_wealth_j ~ Normal(0, 1)
school_environment_ses_j ~ 0.8 * location_wealth_j + noise
school_quality_j ~ Normal(0, 1)
school_style_j ~ Normal(0, 1)
resources_j ~ 0.5 * school_environment_ses_j + 0.6 * school_quality_j + noise
peer_context_j ~ school_environment_ses_j + noise
college_culture_j ~ 0.5 * school_environment_ses_j + 0.4 * school_quality_j + noise
school_factors_j ~ 0.7 * school_quality_j + 0.4 * resources_j + 0.3 * peer_context_j + noise
charter_j ~ Bernoulli(sigmoid(0.3 * school_quality_j - 0.3 * school_environment_ses_j + noise))

school_choice_score_ij ~ -distance(student_location_i, school_location_j)
                         + 0.3 * prior_achievement_i * school_quality_j
                         + 0.3 * student_ses_i * school_environment_ses_j
                         + noise
school_id_i ~ sampled from schools using school_choice_score_ij

student_ses_i ~ Normal(school_environment_ses_home, noise)
prior_achievement_i ~ 0.6 * student_ses_i + noise
motivation_i ~ Normal(0, 1)
tutoring_i ~ 0.7 * student_ses_i + 0.3 * motivation_i + noise
fit_preference_i ~ Normal(0, 1)
student_school_fit_ij ~ -abs(fit_preference_i - school_style_j)

school_effect_component_ij ~ 0.7 * school_factors_j + 0.5 * student_school_fit_ij

sat_latent_ij ~ 0.9 * prior_achievement_i
               + 0.4 * motivation_i
               + 0.4 * tutoring_i
               + school_effect_component_ij
               + noise

sat_takes_test_i ~ Bernoulli(sigmoid(prior_achievement_i + student_ses_i + college_culture_j + noise))
sat_score_i ~ scale sat_latent_i to SAT-like range, for test takers only
```

The true school contribution is known because we created it:

```text
school_effect_component_ij = 0.7 * school_factors_j + 0.5 * student_school_fit_ij
```

This deliberately makes school effects heterogeneous. A school can help students whose needs match its style and help other students less. Aggregating all students and reducing school to `charter` can therefore wash out the effect.

## Experiments To Implement

### Experiment 1: Naive Aggregate Model

Use only school-level aggregates:

```text
charter -> avg_sat
frpm_proxy -> charter
frpm_proxy -> avg_sat
enrollment -> charter
enrollment -> avg_sat
```

Expected result:

The `charter` estimate should be small, wrong sign, or unstable because the graph ignores prior achievement, family selection, school mechanisms, student-school fit, and SAT participation selection.

Diagram:

```mermaid
flowchart LR
    frpm_proxy --> charter
    frpm_proxy --> avg_sat
    enrollment --> charter
    enrollment --> avg_sat
    charter --> avg_sat
```

### Experiment 2: Aggregate Model With Participation

Use:

```text
charter -> avg_sat
charter -> sat_participation_rate
frpm_proxy -> charter
frpm_proxy -> sat_participation_rate
frpm_proxy -> avg_sat
enrollment -> sat_participation_rate
enrollment -> avg_sat
sat_participation_rate -> avg_sat
```

Expected result:

This should show that participation matters, but it is not automatically a clean control. In different causal stories it can be a mediator, collider, or selection proxy. The article should present this as sensitivity, not as the one correct graph.

Diagram:

```mermaid
flowchart LR
    charter --> avg_sat
    charter --> sat_participation_rate
    frpm_proxy --> charter
    frpm_proxy --> sat_participation_rate
    frpm_proxy --> avg_sat
    enrollment --> sat_participation_rate
    enrollment --> avg_sat
    sat_participation_rate --> avg_sat
```

### Experiment 3: Aggregate Model With Normally Hidden Background

Use school-level averages of variables that are usually hidden:

```text
avg_student_ses -> avg_prior_achievement
avg_student_ses -> charter
avg_student_ses -> avg_sat
avg_student_ses -> school_quality_proxy
avg_prior_achievement -> avg_sat
avg_tutoring -> avg_sat
avg_school_fit -> avg_sat
school_quality_proxy -> avg_sat
charter -> avg_sat
```

Expected result:

The model should explain much more of `avg_sat`, and the charter estimate should become less rhetorically important. This shows why missing student composition and fit matter.

Diagram:

```mermaid
flowchart LR
    avg_student_ses --> avg_prior_achievement
    avg_student_ses --> charter
    avg_student_ses --> avg_sat
    avg_student_ses --> school_quality_proxy
    avg_prior_achievement --> avg_sat
    avg_tutoring --> avg_sat
    avg_school_fit --> avg_sat
    school_quality_proxy --> avg_sat
    charter --> avg_sat
```

### Experiment 4: Student-Level Model

Use the synthetic student-level data:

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

Expected result:

This should recover the school mechanisms more credibly than the aggregate models because it keeps individual background, school exposure, and fit separate.

Diagram:

```mermaid
flowchart LR
    student_ses --> prior_achievement
    student_ses --> tutoring
    student_ses --> school_choice
    prior_achievement --> school_choice
    prior_achievement --> sat_score
    motivation --> tutoring
    motivation --> sat_score
    tutoring --> sat_score
    school_choice --> school
    school --> school_factors
    school --> student_school_fit
    school_factors --> sat_score
    student_school_fit --> sat_score
```

## What To Compare

For each graph, compare:

- what treatment it estimates
- what outcome it uses
- which backdoor paths it claims to close
- which hidden variables are still missing
- whether the estimate is close to the known synthetic ground truth
- whether the model estimates an average effect, a conditional effect, or a mechanism proxy

Important: an edge means "we assume a causal path exists." It does not mean the effect is large. A weak path and a strong path look the same in a DAG, so effect size must be reported separately.

## What We Want To Demonstrate

The article should show:

1. A simple aggregate model can produce a small estimated school effect.
2. The small estimate can happen even when the true school effect exists.
3. Adding missing variables changes the estimate.
4. Student-level data supports better questions than aggregate school data.
5. DoWhy is useful for making assumptions explicit, not for proving broad claims automatically.
6. The problem is not "average effects are bad"; the problem is using an average effect to answer an individual or conditional question.

## Diagram Recommendation

For documentation:

```text
Use Mermaid.
```

Reasons:

- works directly in Markdown on GitHub-like renderers
- no JavaScript build step
- good enough for DAGs and article drafts
- easy to edit while discussing graph assumptions

For a future interactive article:

```text
Use React Flow with ELK layout, or Cytoscape.js if graph analysis matters.
```

React Flow is the best fit if we want an editable comparison UI where readers can drag nodes, toggle edges, and compare assumptions. ELK layout is a good companion because causal DAGs need stable layered layouts, not force-directed movement.

Cytoscape.js is the better fit if we want graph visualization plus graph algorithms, filtering, selection, and richer network-analysis behavior.

Recommendation:

```text
Start with Mermaid in Markdown.
Move to React Flow + ELK only if the article becomes interactive.
Use Cytoscape.js only if we need graph-analysis features, not just diagram comparison.
```

## Implementation Plan

Create a new script:

```text
src/sat_causality_benchmark/synthetic_school.py
```

It should:

1. Generate school-level data.
2. Assign students to schools with selection by SES, prior achievement, location, and noise.
3. Generate student-level SAT potential outcomes using school factors and student-school fit.
4. Generate observed SAT-taking decisions and observed SAT scores.
5. Aggregate to school-level data.
6. Run naive aggregate, participation-aware aggregate, background-aware aggregate, and student-level models.
7. Print true effect vs estimated effects.
8. Save outputs under `data/outputs/synthetic_school/`.
9. Optionally save generated JSONL data under `data/synthetic_school/`.

Keep the first version deterministic with a fixed random seed.

Suggested defaults:

```text
n_schools = 120
students_per_school = 150 to 500
seed = 20260805
```

Output files:

- `data/outputs/synthetic_school/model_results.csv`
- `data/outputs/synthetic_school/model_results.md`
- `data/outputs/synthetic_school/true_effect_summary.json`
- optional `data/synthetic_school/students.jsonl`
- optional `data/synthetic_school/schools.jsonl`
- optional `data/synthetic_school/school_aggregates.jsonl`

Add a project script later:

```toml
sat-causality-synthetic-school = "sat_causality_benchmark.synthetic_school:main"
```

## Acceptance Checks

The first implementation should print and save these checks:

- true mean school mechanism effect on SAT-like points
- true distribution of individual school effects, including positive, negative, and near-zero ranges
- optional counterfactual summary comparing each student at assigned school vs a sampled alternative school
- naive aggregate `charter -> avg_sat` estimate
- aggregate estimate after participation controls
- aggregate estimate after hidden background/proxy controls
- student-level estimate with prior achievement, SES, tutoring, school factors, and fit
- correlation between `charter` and true `school_quality`
- correlation between `frpm_proxy` and `avg_sat`

The expected pattern is:

```text
true school mechanism effect: nonzero
naive aggregate charter estimate: small, wrong sign, or unstable
background-aware aggregate model: closer to the known process, but still an aggregate answer
student-level model: closest to the known mechanism
```

## Success Criteria

The synthetic example is useful if it can show:

- true school effect is nonzero by construction
- simple aggregate graph estimates a misleading small or wrong charter effect
- richer graph/data moves estimates closer to the known process
- individual or conditional effects can exist even when the average charter effect is near zero
- the explanation is understandable without advanced statistics

If the simulation cannot produce that clearly, revise the data-generating process rather than forcing the conclusion.
