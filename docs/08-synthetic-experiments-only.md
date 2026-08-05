# Synthetic Experiments Only

This document explains only the synthetic school experiments.

The purpose of the synthetic experiment is not to prove anything about California schools. The purpose is to create a controlled world where the true causal mechanisms are known, then show how a simplified aggregate graph can miss those mechanisms.

Core lesson:

```text
A weak aggregate charter effect does not settle whether school mechanisms matter.
First compare aggregate labels with aggregate mechanism proxies.
Then use student-level data to inspect individual mechanisms.
```

## 1. Why We Built Synthetic Data

The real California SAT dataset is aggregate. It has school averages, not individual students. It does not contain prior achievement, tutoring, motivation, student-school fit, teacher quality, curriculum, peer context, or individual SAT outcomes.

Synthetic data lets us create those missing variables directly. Because we create the data-generating process, we know the true school mechanisms. That gives us two clean tests:

```text
1. At the aggregate level, does charter recover the same signal as better school-level mechanism proxies?
2. At the student level, can a model recover the individual mechanisms we built into the data?
```

The answer is:

```text
1. No: the aggregate charter label is weak.
2. Yes: student-level mechanism models recover the known synthetic coefficients.
```

Keep the levels separate:

```text
Experiments 1-4:
  school-level aggregate models
  outcome = avg_sat

Experiments 5-7:
  student-level models
  outcome = sat_score
```

Do not directly compare the aggregate `charter -> avg_sat` coefficient to the student-level `school_factors -> sat_score` coefficient. The student-level experiments are a follow-up explanation, not the same estimand.

## 2. What Was Generated

Script:

```bash
poetry run sat-causality-synthetic-school
```

Implementation:

```text
src/sat_causality_benchmark/synthetic_school.py
```

Generated data:

- `120` schools
- `39,174` students
- `19,451` SAT takers
- SAT-taking rate: `0.497`
- mean SAT score among test takers: `521.6`

Output files:

- `data/synthetic_school/students.jsonl`
- `data/synthetic_school/schools.jsonl`
- `data/synthetic_school/school_aggregates.jsonl`
- `data/outputs/synthetic_school/model_results.md`
- `data/outputs/synthetic_school/model_results.csv`
- `data/outputs/synthetic_school/true_effect_summary.json`

## 3. Synthetic World

Students have:

- `student_ses`
- `prior_achievement`
- `motivation`
- `tutoring`
- `fit_preference`
- `student_school_fit`
- `sat_takes_test`
- `sat_score`

Schools have:

- `school_quality`
- `school_environment_ses`
- `school_style`
- `resources`
- `peer_context`
- `college_culture`
- `school_factors`
- `charter`

## 4. What Each Factor Means

Student-side factors:

- `student_ses`: rough socioeconomic context for the student. It affects prior achievement, tutoring access, school choice, and SAT participation.
- `prior_achievement`: the student's academic preparation before the SAT. This is the variable missing from the real aggregate SAT dataset.
- `motivation`: extra student-level drive or effort not explained by SES. It affects tutoring and SAT score.
- `tutoring`: extra preparation outside normal school instruction. It is easier to access for higher-SES or more motivated students.
- `fit_preference`: the kind of school environment the student fits better with. It is not directly an outcome; it is used to compute fit.
- `student_school_fit`: match between the student's preference and the school's style. This is useful because the same school can help one student more than another.
- `sat_takes_test`: whether the student takes the SAT. This matters because school averages are calculated only among test takers.
- `sat_score`: observed SAT-like score for students who took the SAT.

School-side factors:

- `school_quality`: latent school strength before we split it into more concrete pieces. It is not directly observed in the aggregate model.
- `school_environment_ses`: broader socioeconomic context around the school. It shapes student composition and school resources.
- `school_style`: the school's instructional/cultural style. It interacts with `fit_preference` to create `student_school_fit`.
- `resources`: school-side resources, partly driven by environment and quality.
- `peer_context`: peer environment, partly driven by the school's surrounding SES context.
- `college_culture`: how strongly the school context pushes SAT-taking and college preparation.
- `school_factors`: combined school mechanism block. It stands for instruction, resources, peer context, course access, counseling, routines, and school culture.
- `charter`: noisy school label. It is intentionally not the same as `school_quality` or `school_factors`.

Aggregate factors:

- `avg_sat`: school average SAT among test takers.
- `avg_student_ses`: average enrolled student SES.
- `avg_prior_achievement`: average prior achievement among enrolled students.
- `avg_tutoring`: average tutoring/prep access.
- `avg_school_fit`: average student-school fit.
- `sat_participation_rate`: share of students taking SAT.
- `frpm_proxy`: synthetic poverty/composition proxy, similar in spirit to FRPM.
- `school_quality_proxy`: weak aggregate proxy for school mechanisms.

Important design choice:

```text
charter is only a noisy label.
```

It is not the true school mechanism. In the generated data:

```text
corr(charter, school_quality): -0.057
corr(charter, school_factors): -0.090
```

So the synthetic world intentionally makes `charter` a bad proxy for school quality. That is the point: a weak estimate for `charter` should not be read as a weak estimate for all school mechanisms.

High-level structure:

```mermaid
flowchart LR
    students[students] --> assignment[school choice / assignment]
    schools[schools] --> assignment
    assignment --> observed_school[observed school]
    students --> sat_score[SAT score]
    observed_school --> mechanisms[school mechanisms]
    mechanisms --> sat_score
    observed_school --> charter[charter label]
```

## 5. True Data-Generating Graph

The hidden student-level process is:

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
student_ses -> sat_takes_test
prior_achievement -> sat_takes_test
college_culture -> sat_takes_test
sat_takes_test -> observed_school_average
```

Diagram:

```mermaid
flowchart LR
    student_ses[student SES] --> prior[prior achievement]
    student_ses --> tutoring[tutoring]
    student_ses --> choice[school choice]
    prior --> choice
    prior --> sat[SAT score]
    motivation[motivation] --> tutoring
    motivation --> sat
    tutoring --> sat
    choice --> school[school]
    school --> factors[school factors]
    school --> fit[student-school fit]
    factors --> sat
    fit --> sat
    student_ses --> takes[SAT takes test]
    prior --> takes
    culture[college culture] --> takes
    takes --> average[observed school average]
```

In words:

- students differ before SAT
- students are not randomly assigned to schools
- school mechanisms affect SAT
- fit between student and school also affects SAT
- SAT participation is selected, not automatic
- the observed school average depends on who takes the SAT

## 6. Known True Effects

Because the data are synthetic, we know the true coefficients used to generate SAT-like points:

```text
school_factors -> sat_score: +38.50 points
student_school_fit -> sat_score: +27.50 points
```

The combined school-effect component varies across students:

```text
mean: -31.13 points
p10:  -92.38 points
p50:  -30.77 points
p90:  +31.06 points
```

The distribution matters. Some students have positive school-effect components, some have negative components, and some are close to zero:

```text
positive school-effect share: 0.260
near-zero share, abs < 10 points: 0.144
```

This is the individual/conditional effect point. The average can be modest or negative while meaningful variation exists underneath.

The mean is negative here because the fit term includes mismatch penalties. The important point is not that the average is positive; it is that effects vary and the true coefficients are recoverable.

Effect heterogeneity:

```mermaid
flowchart LR
    school_mechanisms[school mechanisms] --> positive[positive effect for some students]
    school_mechanisms --> near_zero[near-zero effect for some students]
    school_mechanisms --> negative[negative effect for some students]
    positive --> average[aggregate average]
    near_zero --> average
    negative --> average
```

## 7. Metric Used

The synthetic experiments use:

```text
OLS with HC3 robust standard errors
```

The table reports:

- `estimate`: adjusted coefficient for the treatment
- `standard_error`: robust standard error
- `p_value`: statistical compatibility with zero under the fitted model
- `r_squared`: model explanatory power, meaning the share of outcome variation explained by the whole model

We used OLS/HC3 here because the synthetic goal is diagnostic:

```text
compare fitted coefficients against the known data-generating process
```

This is not presented as a real-world causal estimate.

## 8. Synthetic Experiment 1: Naive Aggregate Charter Model

Model:

```text
avg_sat ~ charter + frpm_proxy + log_enrollment
```

Graph, with the treatment highlighted:

```mermaid
flowchart LR
    frpm[frpm_proxy] --> charter[charter]
    frpm --> avg_sat[avg_sat]
    enrollment[log_enrollment] --> charter
    enrollment --> avg_sat
    charter --> avg_sat
```

Treatment:

```text
charter
```

Outcome:

```text
avg_sat
```

Unit:

```text
school
```

Rows:

```text
120 schools
```

Result:

```text
charter estimate: -3.32 points
standard error: 7.80
p-value: 0.670
R2: 0.594
```

Interpretation:

The aggregate charter estimate is small and not stable. On its own, this only says the aggregate school label `charter` is weak in this synthetic dataset. It should not be directly compared to the student-level `school_factors` or `student_school_fit` coefficients because those are different estimands.

The same-level aggregate comparison comes later:

```text
aggregate charter model:               -3.32 points
aggregate school_quality_proxy model: +13.38 points
```

That comparison is fairer because both estimates use school-level aggregate data and `avg_sat` as the outcome.

This model demonstrates the failure mode:

```text
small aggregate charter estimate != no aggregate school-mechanism signal
```

What went wrong is treatment mismatch. `charter` is not the true mechanism.

What the graph leaves out:

```mermaid
flowchart LR
    true_factors[school_factors hidden] -. missing .-> avg_sat[avg_sat]
    fit[avg_school_fit hidden] -. missing .-> avg_sat
    prior[avg_prior_achievement hidden] -. missing .-> avg_sat
    charter[charter observed] --> avg_sat
```

## 9. Synthetic Experiment 2: Aggregate Model With Participation

Model:

```text
avg_sat ~ charter
        + frpm_proxy
        + log_enrollment
        + sat_participation_rate
```

Graph:

```mermaid
flowchart LR
    charter[charter] --> avg_sat[avg_sat]
    charter --> participation[sat_participation_rate]
    frpm[frpm_proxy] --> charter
    frpm --> participation
    frpm --> avg_sat
    enrollment[log_enrollment] --> participation
    enrollment --> avg_sat
    participation --> avg_sat
```

Treatment:

```text
charter
```

Outcome:

```text
avg_sat
```

Unit:

```text
school
```

Result:

```text
charter estimate: -9.27 points
standard error: 7.47
p-value: 0.215
R2: 0.652
```

Interpretation:

Adding SAT participation improves `R2` from `0.594` to `0.652`. In the terminology from `METRICS.md`, that means the whole model explains more of the observed variation in `avg_sat`. But the charter estimate is still not recovering the true school mechanisms.

This model shows:

```text
selection into SAT matters, but controlling for participation does not turn charter into school quality
```

## 10. Synthetic Experiment 3: Aggregate Model With Hidden Background

Model:

```text
avg_sat ~ charter
        + avg_student_ses
        + avg_prior_achievement
        + avg_tutoring
        + avg_school_fit
        + school_quality_proxy
```

Graph:

```mermaid
flowchart LR
    ses[avg_student_ses] --> prior[avg_prior_achievement]
    ses --> charter[charter]
    ses --> avg_sat[avg_sat]
    ses --> quality_proxy[school_quality_proxy]
    prior --> avg_sat
    tutoring[avg_tutoring] --> avg_sat
    fit[avg_school_fit] --> avg_sat
    quality_proxy --> avg_sat
    charter --> avg_sat
```

Treatment:

```text
charter
```

Outcome:

```text
avg_sat
```

Unit:

```text
school
```

Result:

```text
charter estimate: -4.42 points
standard error: 4.58
p-value: 0.334
R2: 0.876
```

Interpretation:

Adding normally hidden background variables greatly improves `R2`:

```text
R2 moves from 0.594 to 0.876
```

But `charter` remains weak. That is expected because `charter` is still only a label. The model explains average SAT much better once it sees student composition and a school-quality proxy.

Main lesson:

```text
The missing variables matter more than the charter label.
```

## 11. Synthetic Experiment 4: Aggregate School-Quality Proxy

Model:

```text
avg_sat ~ school_quality_proxy
        + charter
        + avg_student_ses
        + avg_prior_achievement
        + avg_tutoring
        + avg_school_fit
```

Graph:

```mermaid
flowchart LR
    quality_proxy[school_quality_proxy] --> avg_sat[avg_sat]
    charter[charter] --> avg_sat
    ses[avg_student_ses] --> avg_sat
    prior[avg_prior_achievement] --> avg_sat
    tutoring[avg_tutoring] --> avg_sat
    fit[avg_school_fit] --> avg_sat
    charter --> quality_proxy
    ses --> quality_proxy
```

Treatment:

```text
school_quality_proxy
```

Outcome:

```text
avg_sat
```

Unit:

```text
school
```

Result:

```text
school_quality_proxy estimate: +13.38 points
standard error: 2.28
p-value: 4.25e-09
R2: 0.876
```

Interpretation:

When the treatment is closer to school mechanisms, the aggregate model finds signal. This is still not perfect because it is aggregate and `school_quality_proxy` is not the true student-level mechanism.

For the school-choice framing, this proxy is still useful: when a parent asks which school may help a child, resources, peer context, college culture, counseling, and course access can reasonably be treated as part of the school-side package they are choosing. But the graph should keep broader environment variables separate when they are not part of the school itself.

For example:

```text
school_environment_ses -> resources
school_environment_ses -> peer_context
school_environment_ses -> college_culture
resources + peer_context + college_culture -> school_quality_proxy
```

So `school_quality_proxy` carries school-side signal, but it may still partly reflect environment. That is why it is better than `charter`, but not a clean direct measure of school quality.

This separates two claims:

```text
charter has weak signal
school mechanisms have signal
```

Those are not the same claim.

## 12. Synthetic Experiment 5: Student-Level Charter Model

Model:

```text
sat_score ~ charter
          + student_ses
          + prior_achievement
          + motivation
          + tutoring
```

Graph, with the treatment highlighted:

```mermaid
flowchart LR
    student_ses[student_ses] --> prior[prior_achievement]
    student_ses --> tutoring[tutoring]
    student_ses --> choice[school_choice]
    prior --> choice
    choice --> school[school]
    school --> charter[charter label]
    prior --> sat[sat_score]
    motivation[motivation] --> tutoring
    motivation --> sat
    tutoring --> sat
    charter[charter] --> sat
```

This diagram is more complete than the regression formula. The formula includes `charter` as a student-row variable, but `charter` is really inherited from the school a student attends. In the synthetic data, students are not randomly assigned to schools:

```text
student_ses -> school_choice -> school -> charter
prior_achievement -> school_choice -> school -> charter
```

So `student_ses` does connect to `charter`, but mostly through school choice and school assignment. If we collapse the school-choice process into one observed row-level variable, the shortcut is:

```text
student_ses -> charter
prior_achievement -> charter
```

The explicit path is better because it reminds us that `charter` is a property of the chosen school, not a student trait.

Treatment:

```text
charter
```

Outcome:

```text
sat_score
```

Unit:

```text
student SAT taker
```

Rows:

```text
19,451 SAT takers
```

Result:

```text
charter estimate: -6.72 points
standard error: 0.96
p-value: 2.01e-12
R2: 0.587
```

Interpretation:

At student level, `charter` is still not the right treatment. The coefficient is statistically precise because there are many student rows, but it is still a weak label-level effect.

This is an important distinction. The model has `19,451` SAT taker rows. With that many observations, even a small average difference can have a small standard error and a tiny p-value. Here the estimate is:

```text
charter estimate: -6.72 points
standard error:    0.96 points
```

So the model can say fairly precisely:

```text
under this regression specification, the remaining charter/non-charter difference is about -6.7 SAT-like points
```

But that does not mean `charter` is the right causal variable. In the synthetic data, `charter` was deliberately created as a noisy label, not as the real school mechanism:

```text
corr(charter, school_quality): -0.057
corr(charter, school_factors): -0.090
```

So the small p-value mostly says:

```text
with many rows, the model can detect a small label-level difference
```

It does not say:

```text
charter captures school quality
charter captures the mechanisms that affect students
charter is the right treatment for the article's parent-level question
```

This is why statistical precision and causal meaning must be separated. A coefficient can be precisely estimated and still answer the wrong question.

Important distinction:

```text
statistically precise != conceptually correct treatment
```

In this synthetic world, the next two models are more meaningful because they replace the coarse label with the actual mechanisms used to generate SAT scores:

```text
school_factors
student_school_fit
```

## 13. Synthetic Experiment 6: Student-Level School-Factors Model

Model:

```text
sat_score ~ school_factors
          + student_ses
          + prior_achievement
          + motivation
          + tutoring
          + student_school_fit
```

Graph, with the treatment highlighted:

```mermaid
flowchart LR
    student_ses[student_ses] --> prior[prior_achievement]
    student_ses --> tutoring[tutoring]
    prior --> sat[sat_score]
    motivation[motivation] --> tutoring
    motivation --> sat
    tutoring --> sat
    fit[student_school_fit control] --> sat
    factors[school_factors treatment] --> sat
```

Treatment:

```text
school_factors
```

Outcome:

```text
sat_score
```

Unit:

```text
student SAT taker
```

Result:

```text
school_factors estimate: +38.64 points
true coefficient: +38.50 points
standard error: 0.39
p-value: 0.0 in the output table
R2: 0.765
```

Interpretation:

This model recovers the true school-factor coefficient almost exactly because it observes the actual mechanism that generated SAT scores.

The p-value is printed as `0.0` because it is smaller than the numeric display precision in the output table. Read that as:

```text
the fitted coefficient is extremely far from zero relative to its standard error
```

This is the cleanest synthetic proof-of-concept:

```text
when the treatment matches the mechanism, the model recovers the effect
```

## 14. Synthetic Experiment 7: Student-Level Fit Model

Model:

```text
sat_score ~ student_school_fit
          + student_ses
          + prior_achievement
          + motivation
          + tutoring
          + school_factors
```

Graph, with the treatment highlighted:

```mermaid
flowchart LR
    student_ses[student_ses] --> prior[prior_achievement]
    student_ses --> tutoring[tutoring]
    prior --> sat[sat_score]
    motivation[motivation] --> tutoring
    motivation --> sat
    tutoring --> sat
    factors[school_factors control] --> sat
    fit[student_school_fit treatment] --> sat
```

Treatment:

```text
student_school_fit
```

Outcome:

```text
sat_score
```

Unit:

```text
student SAT taker
```

Result:

```text
student_school_fit estimate: +27.14 points
true coefficient: +27.50 points
standard error: 0.42
p-value: 0.0 in the output table
R2: 0.765
```

Interpretation:

The model also recovers the heterogeneous fit mechanism. This matters because school effect is not just "good school" or "bad school"; some of the effect depends on whether a school matches the student.

Again, the p-value is printed as `0.0` because it is below the output precision, not because the probability is literally zero.

Main lesson:

```text
individual or conditional mechanisms can exist even when the average label effect is weak
```

Why the aggregate label can miss the mechanism:

```mermaid
flowchart LR
    school[school] --> factors[school_factors]
    school --> fit[student_school_fit]
    school --> charter[charter label]
    factors --> sat[sat_score]
    fit --> sat
    charter -. weak proxy .-> sat
```

## 15. What Can Be Compared Directly

Do not compare every coefficient as if it had the same estimand.

Same-level aggregate comparison:

```text
aggregate charter -> avg_sat:
  -3.32 to -9.27 points depending on aggregate controls

aggregate school_quality_proxy -> avg_sat:
  +13.38 points
```

This supports:

```text
In the aggregate synthetic table, charter is a weak school label, while a better aggregate school-mechanism proxy carries more signal.
```

Student-level mechanism comparison:

```text
school_factors -> sat_score:
  true +38.50, estimated +38.64

student_school_fit -> sat_score:
  true +27.50, estimated +27.14
```

This supports:

```text
When student-level mechanism variables are observed, the model recovers the known student-level data-generating coefficients.
```

The student-level result is not a direct numerical comparison to the aggregate charter coefficient. It is the follow-up explanation for why the aggregate charter label can be uninformative.

## 16. What The Synthetic Experiments Prove

They prove this logical point:

```text
A simple aggregate model can estimate a small effect for a coarse school label while a better aggregate mechanism proxy carries signal.
Then, in a separate student-level experiment, the true individual mechanisms can be recovered when they are observed.
```

They also show why:

- `charter` was a weak proxy for school quality
- aggregate averages and labels hid the mechanism-level story
- SAT participation changed model explanatory power, measured by `R2`
- student background variables mattered
- student-school fit created heterogeneous effects
- better mechanism variables recovered the known coefficients

## 17. What The Synthetic Experiments Do Not Prove

They do not prove:

- California schools have the same data-generating process
- charter schools are good or bad
- the real school-effect coefficient is `38.50` points
- student-school fit is measured in the real dataset
- the real California result is false

The synthetic experiment is a demonstration of a failure mode, not external evidence about California.

## 18. Final Synthetic Conclusion

The final synthetic conclusion is:

```text
At the aggregate level:
charter -> avg_sat was small: -3.32 to -9.27 points depending on controls.
school_quality_proxy -> avg_sat was larger: +13.38 points.

At the student level:
school_factors: true +38.50, estimated +38.64
student_school_fit: true +27.50, estimated +27.14
```

Therefore:

```text
Weak aggregate charter effect does not imply no school-mechanism signal.
The correct interpretation is layered:
1. Aggregate charter is a weak label in this synthetic table.
2. A better aggregate school proxy carries more signal.
3. Student-level mechanisms are recoverable only in the student-level data.
```
