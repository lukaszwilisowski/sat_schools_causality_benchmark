# Meetup Baseline

This is the baseline we should focus on.

The claim reported from the meetup was roughly:

```text
The library proved that school does not impact SAT results.
```

Maybe the exact words were softer, but the important issue is the word "proved". DoWhy can estimate a causal effect under a supplied graph and assumptions. It does not prove a broad real-world statement just because the estimate is small.

The current local recreation of the demo is the model:

```text
charter -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
k12_enrollment -> charter
k12_enrollment -> math_sat
```

This model comes from the cleaned school-only demo in `california_schools_demo.py`.

## Dataset

The model joins three files:

- `satscores.jsonl`
- `schools.jsonl`
- `frpm.jsonl`

The join key is `CDSCode`, but there is a data trap:

- `schools.CDSCode` is 14 characters
- `frpm.CDSCode` is 14 characters
- `satscores.cds` can miss a leading zero

So the code normalizes SAT `cds` with left zero padding before joining:

```python
sat_schools["CDSCode"] = sat_schools["cds"].astype(str).str.zfill(14)
```

After filtering to complete school-level rows, the model has:

- 1,250 joined school rows
- 211 charter rows
- 1,039 non-charter rows
- mean math SAT score: 481.2
- mean FRPM share: 0.559
- median K-12 enrollment: 1,460

## Variables

Treatment:

```text
charter
```

Outcome:

```text
math_sat
```

Backdoor controls:

```text
pct_frpm
k12_enrollment
```

Meaning of the controls:

- `pct_frpm`: percent of students eligible for free/reduced-price meals, used as a rough poverty proxy
- `k12_enrollment`: school enrollment, used as a rough size proxy

## How To Read These Variables

For someone outside the US school system, the names are easy to misread.

`charter` means whether the school is a charter school. A charter school is a publicly funded school that usually has more operational independence than a regular public school. It is not simply "better school" or "private school". In Polish terms, do not read it as exactly `szkola prywatna`, `szkola spoleczna`, or `szkola publiczna`. It is a US-specific school category.

`math_sat` means the school's average SAT math score. SAT is a standardized test used for US college admissions. In this dataset, `math_sat` is not one student's score. It is the average math score among SAT test takers in that school.

`pct_frpm` means the percent of students eligible for free or reduced-price meals. This is often used in US education data as a rough poverty or socioeconomic-status proxy. It is not a perfect income measure. It does not tell us parents' education, tutoring access, home environment, or prior student ability.

`k12_enrollment` means total enrollment from kindergarten through grade 12. In US terms, K-12 covers the whole school path from early primary school through the final high-school grade. Here it is used as a rough school-size variable.

## Causal Graph

The graph says:

```text
charter -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
k12_enrollment -> charter
k12_enrollment -> math_sat
```

In words:

- `charter -> math_sat`: being a charter school may affect average math SAT score. This is the main effect the model tries to estimate.
- `pct_frpm -> charter`: poverty context may affect whether a school is charter. For example, charter schools may be located in different neighborhoods or serve different student populations.
- `pct_frpm -> math_sat`: poverty context may affect math SAT score. This is plausible because family resources, preparation, tutoring, and school resources often correlate with poverty.
- `k12_enrollment -> charter`: school size may affect whether a school is charter, or charter schools may tend to be a different size than regular public schools.
- `k12_enrollment -> math_sat`: school size may affect average math SAT score, or at least be associated with resources, course availability, peer groups, and student composition.

The important causal idea is the backdoor path. If poverty context affects both charter status and SAT score, then a raw charter/non-charter comparison is biased. The model tries to close that backdoor path by adjusting for `pct_frpm`. It does the same for `k12_enrollment`.

This is a more concrete model than the toy proxy models because it uses a real school attribute: charter status.

But it is still not a model of "school quality" in general. It is a model of one school category: charter vs non-charter.

## Result

The local DoWhy baseline estimates:

```text
estimated effect: about -8.83 math SAT points
```

Narrow interpretation:

```text
In this aggregate dataset, under a graph that adjusts only for FRPM share and K-12 enrollment, the estimated average effect of charter status on average math SAT score is about -8.83 points.
```

That is the strongest safe reading of the result.

## What This Does Not Prove

It does not prove:

- school does not impact SAT results
- charter status has no effect for any subgroup
- all schools are interchangeable
- teachers do not matter
- peer effects do not matter
- curriculum does not matter
- individual students would perform the same in any school

It also does not prove the opposite. It does not prove that school strongly affects SAT results.

It only gives one estimate for one treatment under one graph.

## Why The Broad Meetup Conclusion Is Too Strong

The broad claim fails for several reasons.

First, the treatment is not "school". The treatment is `charter`. A charter/non-charter comparison cannot answer whether school quality, teachers, peer group, curriculum, or environment affect SAT results.

Second, the outcome is an aggregate school average. It is not an individual-student SAT outcome. Averages can hide heterogeneous effects.

Third, the controls are very limited. FRPM and enrollment are useful, but they do not adjust for prior ability, parental education, tutoring, school funding, teacher quality, peer effects, curriculum, local culture, admissions, retention, or who chooses to take the SAT.

Fourth, charter status is not randomly assigned. Families choose schools, schools exist in different places, and student populations differ before SAT is measured.

Fifth, SAT participation is selected. Average SAT score depends on which students take the test.

So if someone says:

```text
DoWhy proved school does not impact SAT results.
```

The correct response is:

```text
No. DoWhy estimated a small adjusted average effect for charter status on school-level math SAT under a simplified graph. That does not support the broad conclusion.
```

## What DoWhy Actually Did

DoWhy did useful work:

- it encoded the graph
- it identified the estimand under the graph
- it estimated the effect with linear regression
- it ran refutation checks

The refuters did not materially change the estimate in the current run:

- `random_common_cause`
- `data_subset_refuter`

But refuters are not magic. Passing these checks does not validate the graph. It only says the estimate is not fragile under those specific perturbations.

## Baseline Conclusion

The baseline result is:

```text
charter -> math_sat is estimated at about -8.83 points after adjusting for pct_frpm and k12_enrollment.
```

The article conclusion should not be:

```text
The model proves schools do not matter.
```

The article conclusion should be closer to:

```text
This simple DoWhy model does not justify the broad claim that school has no causal impact on SAT results. It estimates one narrow average effect under strong assumptions on aggregate data.
```

## Next Steps

The next docs should test how robust or fragile this baseline is.

### Change The Causal Model If Supported By Data

Possible additions:

- county
- district
- school type
- charter funding type
- SAT participation rate
- school status
- geography
- continuous enrollment instead of only one size proxy

Each added variable needs a causal argument. We should avoid adding controls mechanically.

### Look For Counterarguments And Anti-Examples

Useful checks:

- compare charter and non-charter schools within the same county
- compare high-FRPM and low-FRPM schools separately
- inspect schools with high SAT participation but lower average scores
- inspect schools with low SAT participation but high average scores
- check whether the result changes by school type
- check whether weighted averages change the story

These checks can show whether the baseline result is stable or hiding subgroup behavior.

### Investigate Other Methods

Possible methods:

- richer regression outside DoWhy
- matching or propensity scores
- sensitivity analysis for omitted confounding
- subgroup analysis
- variance analysis across schools and counties
- synthetic data simulation

The goal is not to force the answer. The goal is to test whether the claimed proof survives better scrutiny.

### Synthetic Dataset Proposal

A synthetic dataset can demonstrate the failure mode clearly.

Build simulated students with:

- prior ability
- family resources
- teacher quality
- peer quality
- school resources
- SAT participation decision
- final SAT score

Then define a true data-generating process where school quality affects some students. Aggregate to school-level averages and run a simplified DoWhy graph. If the simplified graph fails to recover the true effect, that becomes a concrete anti-example to the reasoning pattern.

This would not prove the California schools result is wrong. It would prove that a simple aggregate DoWhy model can miss real school effects even when those effects exist in the underlying data-generating process.
