# Meetup Baseline

This is the baseline we should focus on, because it is closest to the meetup story and also shows the main rhetorical risk.

The claim reported from the meetup was roughly:

```text
The library proved that school does not impact SAT results.
```

Maybe the exact words were softer, but the important issue is the word "proved". DoWhy can estimate a causal effect under a supplied graph and assumptions. It does not prove a broad real-world statement just because the estimate is small.

The more precise critique is:

```text
The demo may show a weak adjusted estimate for charter status and average school SAT math score in this dataset. It does not prove that school choice is irrelevant for a particular student.
```

Those are different questions.

Question one:

```text
Across many schools, is the average SAT math score meaningfully different for charter and non-charter schools after adjusting for FRPM share and enrollment?
```

Question two:

```text
For my child, would choosing this school instead of that school change their likely SAT outcome?
```

The meetup claim sounds like it answers question two. The model only tries to answer a narrow version of question one.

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

There is also a graph-direction problem. The graph treats `pct_frpm` and `k12_enrollment` as prior causes of charter status and SAT score. That may be partly reasonable, but it is not guaranteed.

For example:

- `charter -> k12_enrollment` may be plausible if charter status affects school size, grade span, admissions capacity, or retention.
- `charter -> pct_frpm` may be plausible if charter status affects which families apply, which students remain enrolled, or which neighborhoods the school serves.
- `pct_frpm <-> charter` and `k12_enrollment <-> charter` may be more honest shorthand if the observed cross-sectional data cannot determine direction.

This matters because controls are not neutral. If enrollment is partly caused by charter status, adjusting for enrollment may block part of the effect we are trying to estimate. If FRPM share is partly shaped by school choice and retention, adjusting for it can also change the estimand. The simple graph makes one directional claim, but the data do not prove that direction.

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

Even this narrow reading should be understood as an average over observed school-level rows and observed SAT test takers. It is not an average over all students, because the outcome is only defined for students who took the SAT and then summarized at school level.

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

It also cannot disprove causality. At most, it can fail to find a large adjusted average effect for this treatment, outcome, graph, estimator, and dataset. A weak estimate is not the same as evidence that every possible school mechanism has zero causal effect.

## Why The Broad Meetup Conclusion Is Too Strong

The broad claim fails for several reasons.

First, the treatment is not "school". The treatment is `charter`. A charter/non-charter comparison cannot answer whether school quality, teachers, peer group, curriculum, or environment affect SAT results.

Second, the outcome is an aggregate school average. It is not an individual-student SAT outcome. Averages can hide heterogeneous effects.

Third, the controls are very limited. FRPM and enrollment are useful, but they do not adjust for prior ability, parental education, tutoring, school funding, teacher quality, peer effects, curriculum, local culture, admissions, retention, or who chooses to take the SAT.

Fourth, charter status is not randomly assigned. Families choose schools, schools exist in different places, and student populations differ before SAT is measured.

Fifth, SAT participation is selected. Average SAT score depends on which students take the test.

Sixth, some arrows in the graph may point the wrong way or in both directions. Charter status may affect enrollment. Charter status may affect the observed FRPM composition. If a variable is partly downstream of the treatment, treating it as a clean pre-treatment confounder can distort the interpretation.

Seventh, an average effect can be the wrong answer to the practical question. A near-zero average can happen because the treatment truly has little effect, but it can also happen because effects differ across students or schools and partially cancel out. Some students may benefit, some may be harmed, and many may be unaffected. The aggregate average alone cannot tell those cases apart.

So if someone says:

```text
DoWhy proved school does not impact SAT results.
```

The correct response is:

```text
No. DoWhy estimated a small adjusted average effect for charter status on school-level math SAT under a simplified graph. That does not support the broad conclusion.
```

## The Parent-Decision Trap

This is the strongest opening point for the article.

When a parent asks:

```text
Does school matter?
```

they usually mean:

```text
Would my child do better at school A than school B, given my child's needs, ability, motivation, constraints, and peer environment?
```

The baseline model answers something closer to:

```text
If we compare many charter and non-charter schools in this dataset, do their observed average SAT math scores differ after adjusting for FRPM share and enrollment?
```

That is not a useless question, but it is a different question. It is closer to a population-level policy summary than an individual school-choice tool.

The difference matters because people often apply simple decision rules:

```text
no average difference -> school type does not matter -> my choice does not matter
```

That chain is not valid. The model has not estimated an individual treatment effect. It has not compared the same student under two school assignments. It has not modeled prior ability, tutoring, parental education, motivation, peer fit, teacher quality, curriculum fit, or SAT participation. It has not estimated conditional effects for subgroups.

A safer formulation is:

```text
This model does not find evidence that charter status changes average school SAT math scores much, after two aggregate adjustments. It says much less about whether a particular school would help a particular student.
```

This also avoids the opposite overclaim. The critique is not:

```text
Schools definitely matter a lot for every child.
```

The critique is:

```text
This model is too weak and too aggregated to prove that schools do not matter.
```

## Argument Gaps To Avoid

The argument is strong, but a few versions would be too loose.

Do not say:

```text
The average effect is near zero because positive and negative effects cancel out.
```

That is possible, but not shown by the current data. Say instead:

```text
A near-zero average is compatible with cancellation across heterogeneous effects, but it is also compatible with a genuinely small average effect. This dataset cannot separate those stories.
```

Do not say:

```text
There is no correlation, so there is no causation.
```

That is a common but invalid shortcut. Say instead:

```text
The observed charter/SAT relationship is weak under this model, but weak association or a weak adjusted estimate cannot rule out causal effects hidden by aggregation, selection, or missing confounders.
```

Do not say:

```text
DoWhy only shows correlation.
```

That undersells what DoWhy is doing. A better statement is:

```text
DoWhy estimates a causal effect conditional on the graph and identification assumptions. The problem is that the graph and data are too weak to support the broad conclusion.
```

Do not say:

```text
Unknown unknowns mean causal inference is impossible.
```

That is too broad. Say instead:

```text
Unmeasured confounding remains a serious threat here because the dataset lacks important student, family, school, and participation variables.
```

Do not frame the result as evidence that charter schools are bad because the estimate is negative. The estimate is small, observational, aggregate, and graph-dependent. The article should use it as a cautionary example about interpretation, not as a charter-school verdict.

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

Even more precise:

```text
This model estimates one average charter-status effect on school-level SAT math averages among observed test takers. It does not answer the parent-level question of whether a particular school would help a particular child.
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
