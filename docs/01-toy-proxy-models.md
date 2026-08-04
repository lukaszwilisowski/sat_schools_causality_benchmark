# Toy Proxy Models

This note documents the first three models in `sat-causality-baseline`.

These models are not the meetup baseline. They were exploratory proxy models created while we only remembered the meetup graph loosely as something like:

```text
school -> students -> results
school -> results
```

Because the dataset has no direct variable for "school quality", no individual students, and no student-level treatment assignment, these models used crude observable proxies:

- school size
- SAT participation rate
- combined SAT score
- share of test takers scoring at least 1500

They are useful for learning how DoWhy behaves. They are not useful as serious proof or disproof of school effects.

## Dataset Used

These models use only `data/california_schools/satscores.jsonl`.

The code keeps:

- school rows only: `rtype == "S"`
- complete SAT reading, math, and writing averages
- nonzero grade 12 enrollment
- nonzero SAT test takers

This gives 1,250 school-level rows.

Important derived variables:

- `sat_total`: `AvgScrRead + AvgScrMath + AvgScrWrite`
- `test_taker_rate`: `NumTstTakr / enroll12`
- `large_school`: `1` if grade 12 enrollment is at or above the median, else `0`
- `high_participation`: `1` if SAT participation rate is at or above the median, else `0`
- `ge1500_share`: `NumGE1500 / NumTstTakr`
- `high_ge1500_share`: `1` if `ge1500_share` is at or above the median, else `0`

For a Polish reader: grade 12 is the final year of US high school, usually age 17-18. `large_school` means the school is in the larger half of schools by number of final-year students. In this dataset the median is 314 grade-12 students.

## Model 1: Large School To SAT Total

Model name:

```text
three_node_size_participation_score
```

Graph:

```text
large_school -> test_taker_rate
test_taker_rate -> sat_total
large_school -> sat_total
```

Result:

```text
estimated effect: about 80.12 SAT points
```

Interpretation:

This says that under this simple graph, schools in the larger half have an estimated 80.12-point higher combined SAT average.

It does not prove that school size causes higher SAT scores. Large and small schools differ in many ways not included in the graph: location, district wealth, school type, student selection, course availability, local college culture, prior student ability, and family resources.

Conclusion:

```text
Not viable as proof or disproof. Useful only as a toy DoWhy example.
```

## Model 2: High Participation To SAT Total

Model name:

```text
participation_with_size_backdoor
```

Graph:

```text
large_school -> high_participation
large_school -> sat_total
high_participation -> sat_total
```

Result:

```text
estimated effect: about 60.79 SAT points
```

Interpretation:

This asks whether schools with above-median SAT participation have different average combined SAT scores, adjusting only for large/small school status.

It does not prove that participation causes SAT scores to change. SAT participation is also a selection mechanism. A school where only strong college-bound students take SAT can have low participation and high average scores. A school that encourages a broader group to take SAT can have high participation and lower average scores.

Conclusion:

```text
Not viable as proof or disproof. It confuses participation as treatment with participation as selection.
```

## Model 3: High Participation To High GE1500 Share

Model name:

```text
ge1500_share_with_participation_backdoor
```

Graph:

```text
large_school -> high_participation
large_school -> high_ge1500_share
high_participation -> high_ge1500_share
```

Result:

```text
estimated effect: about 0.128
```

Interpretation:

This asks whether above-median SAT participation is associated with being above median in share of test takers scoring at least 1500.

The outcome is binary, not SAT points, so this number cannot be compared directly with the model 1 and model 2 point estimates.

It still has the same selection problem. The score share is calculated only among test takers, not all students.

Conclusion:

```text
Not viable as proof or disproof. It is another toy proxy model.
```

## Overall Conclusion For Models 1-3

Models 1-3 should not be used in the article as evidence that schools matter or do not matter.

Their value is narrower:

- they demonstrate the mechanics of DoWhy
- they show how easy it is to create causal-looking graphs from weak proxies
- they show why proxy choice matters
- they help us separate exploratory experiments from the actual meetup/demo baseline

The article should not spend too much energy defending or attacking these models. The serious focus should move to the recreated demo model in [02 Meetup Baseline](02-meetup-baseline.md).
