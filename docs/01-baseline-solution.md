# Baseline Solution

This document explains the current baseline in plain terms: what data we have, what causal questions the code tries to express, what DoWhy estimates, and what the result does and does not prove.

The goal is not to win the argument yet. The goal is to understand the smallest reproducible version of the meetup-style claim before we challenge it.

## Dataset

The cleaned repository uses the `california_schools/` JSONL files:

- `satscores.jsonl`: SAT aggregates by school or district.
- `schools.jsonl`: school directory data, including charter status.
- `frpm.jsonl`: free/reduced-price meal and enrollment data.
- `schema_summary.json`: table shapes and column names.

The important point is that this is aggregate school-level data. A row does not represent one student. A row represents a school-level or district-level summary, depending on `rtype`.

For the baseline, the code keeps only school-level SAT rows:

- `rtype == "S"`
- complete reading, math, and writing SAT averages
- nonzero grade 12 enrollment
- nonzero SAT test takers

This produces 1,250 school-level SAT rows.

For the charter model, the code joins `satscores.jsonl`, `schools.jsonl`, and `frpm.jsonl`. SAT `cds` values are normalized with left zero padding because some SAT rows miss a leading zero. Without this correction, the join silently loses valid schools.

The joined baseline also produces 1,250 school-level rows.

## What The Dataset Can Represent

The dataset can describe patterns such as:

- schools with higher or lower average SAT scores
- schools with higher or lower SAT participation rates
- charter and non-charter school differences
- rough poverty context through FRPM share
- school size through enrollment columns

The dataset cannot directly represent:

- individual student ability before attending the school
- whether a specific student would do better in another school
- teacher quality
- peer effects
- curriculum quality
- tutoring and family resources
- school selection by families
- admissions or retention behavior by schools
- a before/after change for the same student

That limitation is central. The baseline is about what this aggregate dataset says under a chosen graph. It is not a direct test of whether schools matter for individual students.

## What Is A Causal Model Here?

In DoWhy, the causal model has three parts:

- treatment: the variable whose effect we want to estimate
- outcome: the result we want to explain
- graph: assumptions about what causes what

DoWhy does not discover truth by itself. It takes the graph seriously. If the graph says the only confounders are FRPM and enrollment, then the estimate is conditional on that assumption. If the real world has omitted confounders, the result can be technically valid for the graph and still misleading as a real-world conclusion.

## Baseline Models

The current code runs four models.

### 1. Large School To SAT Total

Model name: `three_node_size_participation_score`

Treatment:

```text
large_school
```

Outcome:

```text
sat_total
```

Graph:

```text
large_school -> test_taker_rate
test_taker_rate -> sat_total
large_school -> sat_total
```

Meaning:

This is a simple proxy model. It asks whether being above the median grade 12 enrollment is associated with combined SAT score, while placing SAT participation rate as a mechanism between school size and score.

This is not a direct school-quality model. `large_school` is not "the school effect"; it is only a crude school-level variable.

Result:

```text
estimated effect: about 80.12 SAT points
```

Baseline interpretation:

This is not a small raw SAT difference. But it should not be treated as proof that school size causally raises SAT scores. Large schools differ from small schools in many ways not represented in this graph.

### 2. High Participation To SAT Total

Model name: `participation_with_size_backdoor`

Treatment:

```text
high_participation
```

Outcome:

```text
sat_total
```

Graph:

```text
large_school -> high_participation
large_school -> sat_total
high_participation -> sat_total
```

Meaning:

This asks whether schools above the median SAT participation rate have different average combined SAT scores, adjusting only for large/small school status.

Result:

```text
estimated effect: about 60.79 SAT points
```

Baseline interpretation:

This estimate is hard to interpret causally. Higher participation can change the tested population. For example, if a school encourages more marginal students to take the SAT, participation could rise while the average score falls. If mostly college-bound students take the test, participation and average scores can move differently.

This model treats participation as a treatment, but participation is also a selection mechanism.

### 3. High Participation To High GE1500 Share

Model name: `ge1500_share_with_participation_backdoor`

Treatment:

```text
high_participation
```

Outcome:

```text
high_ge1500_share
```

Graph:

```text
large_school -> high_participation
large_school -> high_ge1500_share
high_participation -> high_ge1500_share
```

Meaning:

This asks whether schools above the median SAT participation rate are more likely to also be above the median share of test takers scoring at least 1500 combined, adjusting only for school size.

`high_ge1500_share` is built from:

```text
NumGE1500 / NumTstTakr
```

Result:

```text
estimated effect: about 0.128
```

Baseline interpretation:

This is an effect on a binary indicator, not SAT points. It should not be compared directly with the 80.12 or 60.79 point estimates above.

It also inherits the same participation-selection problem.

### 4. Charter To Math SAT

Model name: `charter_frpm_enrollment_math_sat`

Treatment:

```text
charter
```

Outcome:

```text
math_sat
```

Graph:

```text
charter -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
k12_enrollment -> charter
k12_enrollment -> math_sat
```

Meaning:

This is the closest local version of the provided demo script. It asks whether charter status has an adjusted effect on average math SAT score, controlling for:

- `pct_frpm`: share of students eligible for free/reduced-price meals
- `k12_enrollment`: K-12 enrollment

The model has:

- 211 charter rows
- 1,039 non-charter rows
- mean math SAT score of 481.2
- mean FRPM share of 0.559
- median K-12 enrollment of 1,460

Result:

```text
estimated effect: about -8.83 math SAT points
```

Baseline interpretation:

This is the result most similar to a "low effect" meetup conclusion. Under this graph, with this aggregate dataset and this linear estimator, charter status has a small negative adjusted association with math SAT score.

But the defensible conclusion is narrow:

```text
In this aggregate dataset, under a graph that adjusts only for FRPM share and K-12 enrollment, the estimated average effect of charter status on average math SAT score is about -8.83 points.
```

That is very different from:

```text
Schools do not causally affect SAT results.
```

The second statement is not supported by this baseline.

## Refuters

The script runs two DoWhy refuters for each model:

- `random_common_cause`
- `data_subset_refuter`

The refuters did not materially change the estimates in the current run.

That is useful, but limited. It means the estimates are stable against these specific checks. It does not mean the causal graph is correct. It does not solve omitted confounding. It does not turn aggregate data into student-level evidence.

## Baseline Conclusion

The baseline gives us a reproducible starting point:

- The data loads cleanly from JSONL.
- The school/SAT/FRPM join is reproducible after CDS normalization.
- The simple proxy models produce visible estimates.
- The charter model produces a small adjusted effect on average math SAT.
- DoWhy can identify and estimate effects under these supplied graphs.

The baseline does not prove:

- that school has no causal effect on SAT results
- that charter status has no real effect for any subgroup
- that individual students would be unaffected by school quality
- that teachers, peers, curriculum, or environment do not matter
- that the meetup conclusion was correct

The baseline proves something narrower: with these variables, these assumptions, and this aggregate data, the estimated average effects are what the script prints.

## Why The Baseline Is Weak

The main weaknesses are:

- Treatment proxies are crude. `large_school`, `high_participation`, and `charter` are not direct measures of school quality.
- Outcomes are aggregate averages. They hide student-level variation.
- Important confounders are missing.
- SAT participation is self-selected.
- FRPM is a rough socioeconomic proxy, not a complete adjustment.
- The graph is simple enough to explain, but too simple to settle the real question.
- Linear regression may miss nonlinear and heterogeneous effects.

The most important conceptual issue is that "average school-level SAT score" and "what would happen to a particular student in a different school" are different causal questions.

## Next Steps To Test

These are the next directions to discuss in later docs.

### Change The Causal Model

Try richer models that are still supported by the current data:

- add county
- add district
- add school type
- add charter funding type
- add school size as continuous enrollment, not only binary large/small
- add SAT participation rate as a confounder or mediator, depending on the question
- compare math, reading, writing, and total SAT separately
- compare unweighted school averages with test-taker-weighted averages

The rule should be: every new edge in the graph needs a real argument, not just a hope that more variables will improve the estimate.

### Find Counterarguments Or Anti-Examples

Look for cases where the baseline conclusion would be misleading:

- counties where charter and non-charter schools differ strongly in FRPM composition
- schools with high participation but lower average scores due to broader test taking
- schools with low participation and high average scores because only selected students test
- school categories where average effects differ by subgroup
- examples where aggregate averages hide opposite patterns across subgroups

This can help show why a small average effect does not settle the individual-student question.

### Use Other Methods

Possible methods:

- regression with richer controls outside DoWhy
- matching or propensity-score style comparisons
- sensitivity analysis for omitted confounding
- subgroup analysis
- variance analysis across schools and counties
- simulation to show how omitted variables can hide real causal effects

The goal would not be to force a conclusion. The goal would be to test how fragile the baseline is.

### Build A Synthetic Dataset

A synthetic dataset could make the critique easier to understand.

For example, create simulated students with:

- prior ability
- family resources
- teacher quality
- peer quality
- school resources
- SAT participation decision
- final SAT score

Then build a true data-generating process where school quality affects some students. After that, aggregate the data to school averages and run a simplified baseline graph. If the simple graph misses or shrinks the known true effect, that becomes a concrete demonstration of why the meetup-style conclusion is unsafe.

This would not prove the California result is wrong. It would prove the reasoning pattern is dangerous: a simple aggregate model can fail even when school is truly causal in the underlying process.

## Working Thesis After Baseline

The baseline result is useful, but only as a starting point.

The strongest current thesis is:

```text
DoWhy did not prove that schools do not affect SAT results. It estimated effects under simplified graphs on aggregate school-level data. Those estimates are too dependent on the graph, proxies, and missing variables to support the broad claim.
```

That is the claim we can now test, refine, or weaken with better models.
